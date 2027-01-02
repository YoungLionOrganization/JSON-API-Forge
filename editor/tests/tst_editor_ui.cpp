#include "ApiClient.hpp"
#include "ChatView.hpp"
#include "CodeEditor.hpp"
#include "ConnectionDialog.hpp"
#include "DocumentCodec.hpp"
#include "EditorSettings.hpp"
#include "MainWindow.hpp"
#include "NodeGraphEditor.hpp"
#include "TeamWorkspace.hpp"
#include "VisualDesigner.hpp"

#include <QApplication>
#include <QCheckBox>
#include <QAction>
#include <QCryptographicHash>
#include <QMimeData>
#include <QDialogButtonBox>
#include <QDir>
#include <QComboBox>
#include <QSpinBox>
#include <QDockWidget>
#include <QFile>
#include <QHostAddress>
#include <QElapsedTimer>
#include <QJsonArray>
#include <QJsonDocument>
#include <QLabel>
#include <QLineEdit>
#include <QListWidget>
#include <QMessageBox>
#include <QPushButton>
#include <QPlainTextEdit>
#include <QTabWidget>
#include <QSettings>
#include <QScrollBar>
#include <QSharedPointer>
#include <QSignalBlocker>
#include <QSignalSpy>
#include <QSplitter>
#include <QStackedWidget>
#include <QStatusBar>
#include <QTableWidget>
#include <QTcpServer>
#include <QTcpSocket>
#include <QTemporaryDir>
#include <QTest>
#include <QTextEdit>
#include <QTimer>
#include <QVariantAnimation>
#include <QToolButton>
#include <QTreeWidget>

#include <algorithm>
#include <functional>

namespace {
const QByteArray TestSession("jfe_session_9M2vK7pQ4xR8sT6wY3nC5aH1dL0uB7eF9qA2sD4gH6jK8mN");

// Qt 6.8's QTRY macros narrow chrono::rep under -Wconversion on LP64.
bool waitUntil(const std::function<bool()> &condition, int timeoutMs = 5000)
{
    QElapsedTimer timer;
    timer.start();
    while (!condition() && timer.elapsed() < timeoutMs) { QTest::qWait(10); }
    return condition();
}

class WorkspaceServer final : public QTcpServer {
public:
    struct Response {
        QByteArray body = QByteArray("{}");
        QByteArray status = QByteArray("200 OK");
        int delay = 0;
    };
    QList<QByteArray> requests;
    std::function<Response(const QByteArray &)> respond;

    WorkspaceServer()
    {
        connect(this, &QTcpServer::newConnection, this, [this] {
            while (hasPendingConnections()) {
                auto *socket = nextPendingConnection();
                connect(socket, &QTcpSocket::disconnected, socket, &QObject::deleteLater);
                const auto bytes = QSharedPointer<QByteArray>::create();
                connect(socket, &QTcpSocket::readyRead, this, [this, socket, bytes] {
                    bytes->append(socket->readAll());
                    const auto headerEnd = bytes->indexOf("\r\n\r\n");
                    if (headerEnd < 0 || socket->property("responded").toBool()) { return; }
                    qint64 length = 0;
                    for (const auto &line : bytes->left(headerEnd).split('\n')) {
                        if (line.toLower().startsWith("content-length:")) { length = line.mid(15).trimmed().toLongLong(); }
                    }
                    if (bytes->size() < headerEnd + 4 + length) { return; }
                    socket->setProperty("responded", true);
                    requests.append(*bytes);
                    const auto response = respond ? respond(*bytes) : Response{};
                    const auto output = QByteArray("HTTP/1.1 ") + response.status
                        + QByteArray("\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: ")
                        + QByteArray::number(response.body.size()) + QByteArray("\r\n\r\n") + response.body;
                    QTimer::singleShot(response.delay, socket, [socket, output] {
                        socket->write(output);
                        socket->disconnectFromHost();
                    });
                });
            }
        });
    }

    QUrl url() const { return QUrl(QStringLiteral("http://127.0.0.1:%1").arg(serverPort())); }
};

QByteArray requestHeader(const QByteArray &request, const QByteArray &name)
{
    const auto headerEnd = request.indexOf("\r\n\r\n");
    if (headerEnd < 0) { return {}; }
    for (const auto &line : request.left(headerEnd).split('\n')) {
        const auto colon = line.indexOf(':');
        if (colon > 0 && line.left(colon).compare(name, Qt::CaseInsensitive) == 0) {
            return line.mid(colon + 1).trimmed();
        }
    }
    return {};
}

QJsonObject capabilities(const QStringList &permissions)
{
    QJsonArray values;
    for (const auto &permission : permissions) { values.append(permission); }
    return {{QStringLiteral("collaboration"), true}, {QStringLiteral("database_browser"), true},
            {QStringLiteral("calls"), true}, {QStringLiteral("call_client_revision"), 2}, {QStringLiteral("rank"), 100},
            {QStringLiteral("permissions"), values}};
}

QJsonObject spaces()
{
    return {{QStringLiteral("areas"), QJsonArray{
        QJsonObject{{QStringLiteral("id"), QStringLiteral("alpha")}, {QStringLiteral("name"), QStringLiteral("Alpha")}},
        QJsonObject{{QStringLiteral("id"), QStringLiteral("beta")}, {QStringLiteral("name"), QStringLiteral("Beta")}}}}};
}

QJsonObject messages(const QString &body)
{
    return {{QStringLiteral("messages"), QJsonArray{QJsonObject{{QStringLiteral("body"), body}}}}};
}

void deliver(ApiClient &api, const QString &operation, const QJsonObject &payload)
{
    api.jsonReceived(operation, payload);
}

QTableWidgetItem *propertyValue(VisualDesigner *designer, const QString &key)
{
    auto *table = designer->findChild<QTableWidget *>(QStringLiteral("propertyTable"));
    for (int row = 0; row < table->rowCount(); ++row) {
        if (table->item(row, 0)->text() == key) { return table->item(row, 1); }
    }
    return nullptr;
}
} // namespace

class EditorUiTests final : public QObject {
    Q_OBJECT
private slots:
    void initTestCase();
    void cleanup();
    void sidebarReclaimsSpace();
    void sidebarResponsivePreference();
    void compactTeamKeepsNavigation();
    void credentialHeaderParsingPreservesTokenCase_data();
    void credentialHeaderParsingPreservesTokenCase();
    void disconnectRevokesSession();
    void localSaveChecksRevision();
    void localConflictReload();
    void reviewLocalMerge();
    void reviewRemoteOverlap();
    void connectionSecretIsolation();
    void savedConnectionIsolation();
    void accountChangeRequiresDiscard();
    void nativePluginConsent();
    void nativePluginRecovery();
    void localFileChangeNotice();
    void invalidLocalInputPreservesDocument();
    void duplicateMembersKeepOriginalCode();
    void repeatedVisualModePreservesEdits();
    void visualUndoHistoryBelongsToDocument();
    void visualUndoByteLimit();
    void localProjectRefreshPreservesDocumentAndSelection();
    void remoteSavesRemainSerialized();
    void mismatchedSaveDigestKeepsBase();
    void failedRemoteSaveAllowsRetry();
    void expiredSessionPreservesEdits_data();
    void expiredSessionPreservesEdits();
    void remoteSaveRevisionCheckBlocksNewWrites_data();
    void remoteSaveRevisionCheckBlocksNewWrites();
    void canceledRemoteSaveReleasesPendingState();
    void repeatedGraphModePreservesEdits();
    void openingDocumentDoesNotSerializePreviousMode();
    void visualPropertyTypesAndPalette();
    void visualPreservesLargeIntegers();
    void visualRejectsMultiplePropertyValues();
    void visualNestedEditsUndoAndReorder();
    void visualStructuredAndNewPropertyDialogs();
    void spacesExplainAvailabilityAndKeepComposerVisible();
    void founderStartupRecoversCapabilityFailure();
    void cancelledProjectSelectionRestoresSelection();
    void staleDocumentResponsesAreIgnored();
    void workerRefreshRespectsPermissionsAndGlobalScope();
    void failedMessagePreservesDraftAndPreventsDuplicatePosts();
    void workspaceIgnoresStaleResponsesAndKeepsAreaDrafts();
    void memberRevisionConflict();
    void olderMessagePages();
    void messageSnapshotCannotOverwriteReturnedSpace_data();
    void messageSnapshotCannotOverwriteReturnedSpace();
    void workspaceListSnapshotCannotOverwriteCurrent_data();
    void workspaceListSnapshotCannotOverwriteCurrent();
    void noteAcknowledgementPreservesNewerEdits();
    void resetClearsSessionData();
    void founderWildcardPermissions();
    void restrictedNotesCarryReaderRank();
    void conversationKeepsSelectionAndEscapesContent();
    void conversationRefreshKeepsSelectedMessageAtBottom();
    void composerSupportsMultilineAndFilePaste();
    void composerWrapsAndRejectsEmptySend();
    void oldCallClientExplainsRequiredUpdate();
    void staleCallFailureDoesNotCancelNewAreaCall_data();
    void staleCallFailureDoesNotCancelNewAreaCall();
    void staleSessionResponseIsDiscarded_data();
    void staleSessionResponseIsDiscarded();
    void backgroundRefreshAndDownloadIntegrity();
    void liveServerContract();

private:
    QTemporaryDir m_settings;
};

void EditorUiTests::initTestCase()
{
    QVERIFY(m_settings.isValid());
    QSettings::setDefaultFormat(QSettings::IniFormat);
    QSettings::setPath(QSettings::IniFormat, QSettings::UserScope, m_settings.path());
    QCoreApplication::setOrganizationName(QStringLiteral("Cavanshirpro"));
    QCoreApplication::setApplicationName(QStringLiteral("JSON API Forge Editor"));
}

void EditorUiTests::cleanup()
{
    QSettings().clear();
}

void EditorUiTests::sidebarReclaimsSpace()
{
    MainWindow window(nullptr, false);
    window.resize(1280, 800);
    window.show();
    QTest::qWait(30);
    auto *splitter = window.findChild<QSplitter *>(QStringLiteral("rootSplitter"));
    auto *sidebar = window.findChild<QWidget *>(QStringLiteral("sidebar"));
    const int original = sidebar->width();
    QVERIFY(original >= 220);
    window.toggleSidebar();
    QVERIFY(window.m_sidebarAnimation != nullptr);
    // Verify the intermediate layout without depending on a busy runner's frame timing.
    window.m_sidebarAnimation->pause();
    window.m_sidebarAnimation->setCurrentTime(window.m_sidebarAnimation->duration() / 2);
    QVERIFY(sidebar->isVisible());
    QVERIFY(sidebar->width() > 0 && sidebar->width() < original);
    QVERIFY(splitter->widget(1)->width() > splitter->width() - original);
    window.m_sidebarAnimation->resume();
    QVERIFY(waitUntil([&] { return sidebar->isHidden(); }));
    QVERIFY(waitUntil([&] { return (splitter->widget(1)->geometry()) == (splitter->contentsRect()); }));
    QCOMPARE(splitter->widget(1)->geometry(), splitter->contentsRect());
    window.toggleSidebar();
    QVERIFY(waitUntil([&] { return sidebar->isVisible() && sidebar->width() == original; }));
    QCOMPARE(sidebar->width(), original);
    for (int count = 0; count < 8; ++count) { window.toggleSidebar(); }
    QVERIFY(waitUntil([&] { return sidebar->isVisible() && sidebar->width() == original; }));
    QCOMPARE(sidebar->width(), original);
}

void EditorUiTests::sidebarResponsivePreference()
{
    MainWindow window(nullptr, false);
    window.show();
    window.resize(1280, 800);
    QTest::qWait(20);
    window.resize(820, 640);
    QVERIFY(waitUntil([&] { return window.m_sidebar->isHidden(); }));
    window.resize(1280, 800);
    QVERIFY(waitUntil([&] { return window.m_sidebar->isVisible(); }));
    window.toggleSidebar();
    QVERIFY(waitUntil([&] { return window.m_sidebar->isHidden(); }));
    window.resize(820, 640);
    window.resize(1280, 800);
    QVERIFY(window.m_sidebar->isHidden());
}

void EditorUiTests::compactTeamKeepsNavigation()
{
    MainWindow window(nullptr, false);
    window.resize(1024, 640);
    window.show();
    window.showTeamPreview();
    QVERIFY(waitUntil([&] { return window.centralWidget()->isVisible(); }));
    QVERIFY(window.m_teamDock->isVisible());
    QVERIFY(window.m_sidebarButton->isVisible());
}

void EditorUiTests::credentialHeaderParsingPreservesTokenCase_data()
{
    QTest::addColumn<QByteArray>("headerName");
    QTest::newRow("title-case") << QByteArray("Authorization");
    QTest::newRow("lower-case") << QByteArray("authorization");
    QTest::newRow("mixed-case") << QByteArray("aUtHoRiZaTiOn");
}

void EditorUiTests::credentialHeaderParsingPreservesTokenCase()
{
    QFETCH(QByteArray, headerName);
    const auto expected = QByteArray("Bearer ") + TestSession;
    const auto request = QByteArray("GET / HTTP/1.1\r\n") + headerName + QByteArray(": ")
        + expected + QByteArray("\r\n\r\nAuthorization: body-must-not-be-a-header");
    QCOMPARE(requestHeader(request, QByteArray("AUTHORIZATION")), expected);
    QVERIFY(requestHeader(request, QByteArray("authorization")) != QByteArray("Bearer ") + TestSession.toLower());
    const auto bodyOnly = QByteArray("GET / HTTP/1.1\r\nHost: localhost\r\n\r\nAuthorization: ") + expected;
    QVERIFY(requestHeader(bodyOnly, QByteArray("authorization")).isEmpty());
}

void EditorUiTests::disconnectRevokesSession()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    server.respond = [](const QByteArray &) { return WorkspaceServer::Response{QByteArray(), QByteArray("204 No Content"), 0}; };
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    window.m_remoteMode = true;
    window.updateConnectionActions();
    window.show();
    QVERIFY(window.m_disconnectButton->isVisible());
    QVERIFY(window.m_disconnectButton->parentWidget()->objectName() == QStringLiteral("workspaceHeader"));
    window.disconnectServer();
    QVERIFY(waitUntil([&] { return (server.requests.size()) == (1); }));
    QCOMPARE(server.requests.size(), 1);
    QVERIFY(server.requests.first().startsWith("POST /__forge/editor/v1/auth/logout "));
    QCOMPARE(requestHeader(server.requests.first(), QByteArray("Authorization")), QByteArray("Bearer ") + TestSession);
    QVERIFY(!window.m_api->isConfigured());
    QVERIFY(window.m_disconnectButton->isHidden());
}

void EditorUiTests::localFileChangeNotice()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    const QString name = QStringLiteral("app.json");
    const auto path = project.filePath(name);
    const QByteArray original(R"({"v":1})");
    const QString draft = QStringLiteral(R"({"v":2})");
    QVERIFY(DocumentCodec::saveAtomically(path, original, nullptr));
    MainWindow window(nullptr, false);
    window.m_currentProjectPath = project.path();
    window.openLocalDocument(name);
    window.m_codeEditor->setPlainText(draft);
    const auto notice = [&] { return window.m_breadcrumb->text().contains(QStringLiteral("disk")); };
    QVERIFY(!notice());
    QVERIFY(DocumentCodec::saveAtomically(path, R"({"v":3})", nullptr));
    QVERIFY(waitUntil(notice));
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(original));
    QCOMPARE(window.m_codeEditor->toPlainText(), draft);
    QVERIFY(window.m_dirty);
    window.m_codeEditor->insertPlainText(QStringLiteral(" "));
    QVERIFY(notice());

    window.openLocalDocument(name);
    QVERIFY(!notice());
    window.m_codeEditor->setPlainText(draft);
    window.saveDocument();
    QTest::qWait(100);
    QVERIFY(!notice());
    QVERIFY(!window.m_dirty);
    QVERIFY(QFile::remove(path));
    QVERIFY(waitUntil(notice));
    QVERIFY(!window.m_dirty);
    QCOMPARE(window.m_codeEditor->toPlainText(), draft);
    window.showWelcome();
    QVERIFY(!notice());
}

void EditorUiTests::nativePluginRecovery()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    const auto path = project.filePath(QStringLiteral("app.json"));
    const QByteArray original(R"({"name":"preserved"})");
    QVERIFY(DocumentCodec::saveAtomically(path, original, nullptr));
    const QFileInfo module(QString::fromUtf8(FORGE_FAILING_PLUGIN));
    QFile binary(module.absoluteFilePath());
    QVERIFY(binary.open(QIODevice::ReadOnly));
    const auto id = QStringLiteral("fixture.failure");
    const QJsonObject manifest{
        {QStringLiteral("id"), id}, {QStringLiteral("version"), QStringLiteral("1.0.0")},
        {QStringLiteral("apiVersion"), ForgeEditor::PluginApiVersion}, {QStringLiteral("library"), module.fileName()},
        {QStringLiteral("sha256"), DocumentCodec::sha256(binary.readAll())},
    };
    binary.close();
    QTemporaryDir plugins;
    QVERIFY(plugins.isValid());
    QVERIFY(QFile::copy(module.absoluteFilePath(), plugins.filePath(module.fileName())));
    const auto bytes = QJsonDocument(manifest).toJson();
    QVERIFY(DocumentCodec::saveAtomically(plugins.filePath(QStringLiteral("failure.forgeplugin.json")), bytes, nullptr));
    const auto attach = [&plugins](MainWindow &window) {
        delete window.m_pluginManager;
        window.m_pluginManager = new PluginManager({plugins.path()});
        window.reloadPlugins();
    };
    QSettings settings;
    settings.setValue(QStringLiteral("plugins/enabledIds"), QStringList{id});
    settings.setValue(QStringLiteral("plugins/approvedManifests"), QVariantMap{{id, DocumentCodec::sha256(bytes)}});
    qApp->setProperty("fixtureInitialized", false);
    {
        MainWindow forced(nullptr, false, true);
        attach(forced);
        QVERIFY(!qApp->property("fixtureInitialized").toBool());
        QVERIFY(!settings.contains(QStringLiteral("plugins/activation")));
    }
    {
        MainWindow first(nullptr, false);
        attach(first);
        QVERIFY(qApp->property("fixtureInitialized").toBool());
    }
    const auto marker = settings.value(QStringLiteral("plugins/activation")).toMap();
    QCOMPARE(marker.value(QStringLiteral("id")).toString(), id);
    QCOMPARE(marker.value(QStringLiteral("phase")).toString(), QStringLiteral("initialize"));
    qApp->setProperty("fixtureInitialized", false);
    MainWindow recovery(nullptr, false);
    attach(recovery);
    QVERIFY(!qApp->property("fixtureInitialized").toBool());
    recovery.m_currentProjectPath = project.path();
    recovery.openLocalDocument(QStringLiteral("app.json"));
    QCOMPARE(recovery.currentEditorBytes(), original);
    recovery.m_codeEditor->setPlainText(QStringLiteral("{}"));
    QTimer::singleShot(0, &recovery, [] {
        if (auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget())) { dialog->accept(); }
    });
    recovery.managePlugins();
    QVERIFY(!settings.contains(QStringLiteral("plugins/activation")));
    QVERIFY(recovery.pluginApprovals().isEmpty());
    QVERIFY(recovery.m_dirty);
    QByteArray disk;
    QString error;
    QVERIFY(DocumentCodec::readLocal(path, disk, error));
    QCOMPARE(disk, original);
}

void EditorUiTests::accountChangeRequiresDiscard()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configureServer(server.url(), true, &error));
    window.m_remoteMode = true;
    window.m_remoteUsername = QStringLiteral("alice");
    window.m_preferences.rememberConnection({server.url(), window.m_remoteUsername});
    window.m_preferences.save();
    window.m_currentProject = QStringLiteral("Alpha");
    const QByteArray base(R"({"v":1})");
    window.loadDocument(QStringLiteral("app.json"), base, DocumentCodec::sha256(base));
    const auto draft = QStringLiteral(R"({"private":true})");
    window.m_codeEditor->setPlainText(draft);
    QVERIFY(window.m_dirty);
    bool asked = false;
    bool discard = false;
    QTimer timer;
    connect(&timer, &QTimer::timeout, &window, [&] {
        if (auto *connection = qobject_cast<ConnectionDialog *>(QApplication::activeModalWidget())) {
            connection->setInitialMode(ConnectionDialog::AuthenticationMode::SignIn, QStringLiteral("bob"));
            connection->findChild<QCheckBox *>()->setChecked(true);
            connection->accept();
        } else if (auto *prompt = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
            asked = prompt->standardButtons().testFlag(QMessageBox::Discard);
            if (discard && asked) {
                prompt->button(QMessageBox::Discard)->click();
            } else {
                prompt->reject();
            }
        }
    });
    timer.start(10);
    window.connectToServer();
    timer.stop();
    QVERIFY(asked);
    QCOMPARE(window.m_codeEditor->toPlainText(), draft);
    QVERIFY(window.m_dirty);
    QCOMPARE(EditorPreferences::load().lastConnection.username, QStringLiteral("alice"));
    QVERIFY(server.requests.isEmpty());

    discard = true;
    asked = false;
    timer.start(10);
    window.connectToServer();
    timer.stop();
    QVERIFY(asked);
    QVERIFY(!window.m_dirty);
    QVERIFY(window.m_codeEditor->toPlainText().isEmpty());
    QVERIFY(window.m_currentDocument.isEmpty());
    QVERIFY(window.m_currentProject.isEmpty());
    QCOMPARE(EditorPreferences::load().lastConnection.username, QStringLiteral("bob"));
}

void EditorUiTests::savedConnectionIsolation()
{
    QSettings settings;
    const auto first = QStringLiteral("https://first.example/forge");
    const auto second = QStringLiteral("https://second.example");
    const auto unsafe = QStringLiteral("https://user:private-value@bad.example");
    const auto serverKey = QStringLiteral("connection/lastServer");
    const auto accountKey = QStringLiteral("connection/lastUsername");
    const auto historyKey = QStringLiteral("connection/serverHistory");
    settings.setValue(historyKey, QStringList{unsafe, first, QStringLiteral("https://bad.example?token=private-value")});
    settings.setValue(serverKey, first);
    settings.setValue(accountKey, QStringLiteral("alice"));

    auto prefs = EditorPreferences::load();
    QCOMPARE(prefs.serverHistory, QStringList{first});
    ConnectionDialog dialog(QUrl(first), nullptr);
    for (auto *combo : dialog.findChildren<QComboBox *>()) {
        if (combo->isEditable()) {
            QCOMPARE(combo->count(), 1);
            QCOMPARE(combo->itemText(0), first);
        }
    }
    QCOMPARE(prefs.lastConnection.server, QUrl(first));
    QCOMPARE(prefs.lastConnection.username, QStringLiteral("alice"));
    prefs.rememberConnection({QUrl(second), QStringLiteral("bob")});
    prefs.save();
    const auto saved = EditorPreferences::load();
    QCOMPARE(saved.lastConnection.server, QUrl(second));
    QCOMPARE(saved.lastConnection.username, QStringLiteral("bob"));
    QCOMPARE(saved.serverHistory, QStringList({second, first}));
    QVERIFY(!settings.value(historyKey).toStringList().join(u' ').contains(QStringLiteral("private-value")));
    prefs.rememberConnection({QUrl(second), QStringLiteral("bad-account?token=private-value")});
    prefs.save();
    QVERIFY(!settings.contains(accountKey));
    prefs.rememberConnection({QUrl(second), QStringLiteral("bob")});
    prefs.save();
    EditorSettingsDialog edit(prefs);
    auto *servers = edit.findChild<QListWidget *>();
    QVERIFY(servers);
    delete servers->takeItem(0);
    edit.preferences().save();
    QCOMPARE(EditorPreferences::load().serverHistory, QStringList{first});
    QVERIFY(!settings.contains(serverKey));
    QVERIFY(!settings.contains(accountKey));
}

void EditorUiTests::connectionSecretIsolation()
{
    ConnectionDialog dialog(QUrl(QStringLiteral("https://first.example")));
    dialog.setInitialMode(ConnectionDialog::AuthenticationMode::JoinInvitation, QStringLiteral("alice"));
    QComboBox *server = nullptr;
    QComboBox *mode = nullptr;
    for (auto *box : dialog.findChildren<QComboBox *>()) {
        if (box->isEditable()) {
            server = box;
        } else {
            mode = box;
        }
    }
    QVERIFY(server && mode);
    QList<QLineEdit *> secrets;
    for (auto *field : dialog.findChildren<QLineEdit *>()) {
        if (field->echoMode() == QLineEdit::Password) {
            secrets.append(field);
        }
    }
    QCOMPARE(secrets.size(), 3);
    auto fill = [&] {
        for (auto *field : secrets) {
            field->setText(QStringLiteral("private-test-value"));
        }
    };
    auto empty = [&] {
        return std::all_of(secrets.cbegin(), secrets.cend(), [](QLineEdit *field) {
            return field->text().isEmpty() && !field->isUndoAvailable();
        });
    };
    fill();
    dialog.setInitialMode(ConnectionDialog::AuthenticationMode::JoinInvitation, QStringLiteral("bob"));
    QVERIFY(empty());
    fill();
    mode->setCurrentIndex(0);
    QVERIFY(empty());
    fill();
    auto *http = dialog.findChild<QCheckBox *>();
    QVERIFY(http);
    http->setChecked(true);
    server->setCurrentText(QStringLiteral("https://second.example"));
    QVERIFY(empty());
    QVERIFY(dialog.username().isEmpty());
    QVERIFY(!dialog.allowInsecureHttp());
}

void EditorUiTests::nativePluginConsent()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
#ifdef Q_OS_WIN
    const auto library = QStringLiteral("fixture.dll");
#elif defined(Q_OS_MACOS)
    const auto library = QStringLiteral("libfixture.dylib");
#else
    const auto library = QStringLiteral("libfixture.so");
#endif
    const QByteArray bytes("inert unsigned fixture");
    const auto digest = DocumentCodec::sha256(bytes);
    const auto id = QStringLiteral("example.fixture");
    const QJsonObject manifest{
        {QStringLiteral("id"), id}, {QStringLiteral("name"), QStringLiteral("Example")},
        {QStringLiteral("apiVersion"), ForgeEditor::PluginApiVersion}, {QStringLiteral("version"), QStringLiteral("1.0.0")},
        {QStringLiteral("publisher"), QStringLiteral("<b>Sample Vendor</b>")},
        {QStringLiteral("library"), library}, {QStringLiteral("sha256"), digest},
        {QStringLiteral("permissions"), QJsonArray{QStringLiteral("editor.palette")}},
    };
    QVERIFY(DocumentCodec::saveAtomically(directory.filePath(library), bytes, nullptr));
    QVERIFY(DocumentCodec::saveAtomically(directory.filePath(QStringLiteral("test.forgeplugin.json")),
                                          QJsonDocument(manifest).toJson(), nullptr));
    MainWindow window(nullptr, false);
    delete window.m_pluginManager;
    window.m_pluginManager = new PluginManager({directory.path()});
    const auto descriptors = window.m_pluginManager->discover();
    QCOMPARE(descriptors.size(), 1);
    QVERIFY2(descriptors.first().error.isEmpty(), qPrintable(descriptors.first().error));

    QTimer timer;
    int prompts = 0;
    bool informed = false;
    connect(&timer, &QTimer::timeout, &window, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (!dialog) { return; }
        if (auto *tree = dialog->findChild<QTreeWidget *>()) {
            tree->topLevelItem(0)->setCheckState(0, Qt::Checked);
            dialog->accept();
            return;
        }
        auto *details = dialog->findChild<QPlainTextEdit *>(QStringLiteral("pluginTrustDetails"));
        auto *approve = dialog->findChild<QPushButton *>(QStringLiteral("approveNativeCode"));
        auto *consent = dialog->findChild<QCheckBox *>();
        if (!details || !approve || !consent) { dialog->reject(); return; }
        const auto text = details->toPlainText();
        informed = !approve->isEnabled() && text.contains(id) && text.contains(digest)
            && text.contains(QStringLiteral("<b>Sample Vendor</b>")) && text.contains(QStringLiteral("unverified"))
            && text.contains(QStringLiteral("editor.palette")) && text.contains(QStringLiteral("advisory"));
        if (++prompts == 1) { dialog->reject(); return; }
        consent->setChecked(true);
        approve->click();
    });
    timer.start(10);
    window.managePlugins();
    QCOMPARE(prompts, 1);
    QVERIFY(informed);
    QVERIFY(!window.pluginApprovals().contains(id));
    window.managePlugins();
    QCOMPARE(prompts, 2);
    QVERIFY(window.pluginApprovals().contains(id));
    window.managePlugins();
    QCOMPARE(prompts, 2);

    auto changed = manifest;
    changed.insert(QStringLiteral("version"), QStringLiteral("2.0.0"));
    QVERIFY(DocumentCodec::saveAtomically(directory.filePath(QStringLiteral("test.forgeplugin.json")),
                                          QJsonDocument(changed).toJson(), nullptr));
    window.reloadPlugins();
    QVERIFY(window.statusBar()->currentMessage().contains(QStringLiteral("review required")));
    window.managePlugins();
    QCOMPARE(prompts, 3);
    QSettings().remove(QStringLiteral("plugins/approvedManifests"));
    window.reloadPlugins();
    QVERIFY(window.statusBar()->currentMessage().contains(QStringLiteral("review required")));
}

void EditorUiTests::reviewRemoteOverlap()
{
    MainWindow window(nullptr, false);
    window.m_remoteMode = true;
    window.m_currentProject = QStringLiteral("Alpha");
    const QString path = QStringLiteral("app.json");
    const QByteArray base(R"({"v":1})");
    const QByteArray incoming(R"({"v":3})");
    const auto reviewed = DocumentCodec::sha256(incoming);
    window.loadDocument(path, base, DocumentCodec::sha256(base));
    window.m_codeEditor->setPlainText(QStringLiteral(R"({"v":2})"));
    window.m_pendingSaveDocument = path;
    window.m_pendingSaveProject = window.m_currentProject;
    QTimer timer;
    bool blocked = false;
    const QString edited = QStringLiteral(R"({"v":4})");
    connect(&timer, &QTimer::timeout, &window, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (!dialog) { return; }
        if (auto *merge = dialog->findChild<QPushButton *>(QStringLiteral("reviewMerge"))) {
            merge->click();
        } else if (auto *apply = dialog->findChild<QPushButton *>(QStringLiteral("applyMerge"))) {
            auto *draft = dialog->findChild<QPlainTextEdit *>(QStringLiteral("mergeDraft"));
            if (!draft) { dialog->reject(); return; }
            blocked = !apply->isEnabled() && draft->toPlainText().contains(QStringLiteral("<<<<<<< LOCAL"));
            draft->setPlainText(edited);
            if (apply->isEnabled()) { apply->click(); }
            else { dialog->reject(); }
        } else { dialog->reject(); }
    });
    timer.start(10);
    window.showSaveConflict({{QStringLiteral("path"), path}, {QStringLiteral("content"), QString::fromUtf8(incoming)},
                             {QStringLiteral("sha256"), reviewed}});
    QVERIFY(blocked);
    QVERIFY(window.m_dirty);
    QVERIFY(window.m_pendingSaveDocument.isEmpty());
    QCOMPARE(window.m_currentSha256, reviewed);
    QCOMPARE(window.m_baseBytes, incoming);
    QCOMPARE(window.m_codeEditor->toPlainText(), edited);
}

void EditorUiTests::reviewLocalMerge()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    const QString name = QStringLiteral("app.json");
    const auto path = project.filePath(name);
    const QByteArray base("{\n\"a\":1,\n\"b\":1\n}");
    const QByteArray local("{\n\"a\":\"=======\",\n\"b\":1\n}");
    const QByteArray incoming("{\n\"a\":1,\n\"b\":3\n}");
    const QByteArray both("{\n\"a\":\"=======\",\n\"b\":3\n}");
    QVERIFY(DocumentCodec::saveAtomically(path, base, nullptr));
    MainWindow window(nullptr, false);
    window.m_currentProjectPath = project.path();
    window.openLocalDocument(name);
    window.m_codeEditor->setPlainText(QString::fromUtf8(local));
    QVERIFY(DocumentCodec::saveAtomically(path, incoming, nullptr));
    QTimer timer;
    int reviews = 0;
    connect(&timer, &QTimer::timeout, &window, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (!dialog) { return; }
        if (auto *merge = dialog->findChild<QPushButton *>(QStringLiteral("reviewMerge")); merge && merge->isEnabled()) {
            merge->click();
        } else if (auto *apply = dialog->findChild<QPushButton *>(QStringLiteral("applyMerge")); apply && apply->isEnabled()) {
            if (++reviews == 1) { dialog->reject(); }
            else { apply->click(); }
        } else { dialog->reject(); }
    });
    timer.start(10);
    window.saveDocument();
    QCOMPARE(reviews, 1);
    QCOMPARE(window.currentEditorBytes(), local);
    QCOMPARE(window.m_baseBytes, base);
    window.saveDocument();
    QCOMPARE(reviews, 2);
    QCOMPARE(window.currentEditorBytes(), both);
    QCOMPARE(window.m_baseBytes, incoming);
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(incoming));
    QVERIFY(window.m_dirty);
    QByteArray disk;
    QString error;
    QVERIFY(DocumentCodec::readLocal(path, disk, error));
    QCOMPARE(disk, incoming);
    window.saveDocument();
    QVERIFY(!window.m_dirty);
    QVERIFY(DocumentCodec::readLocal(path, disk, error));
    QCOMPARE(disk, both);
}

void EditorUiTests::localConflictReload()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    const auto name = QStringLiteral("app.json");
    const auto path = project.filePath(name);
    const QByteArray base(R"({"v":1})");
    const QByteArray latest(R"({"v":3})");
    const QString edit = QStringLiteral(R"({"v":4})");
    MainWindow window(nullptr, false);
    window.m_preferences.confirmDiscard = false;
    window.m_currentProjectPath = project.path();
    window.loadDocument(name, base, DocumentCodec::sha256(base));
    window.m_codeEditor->setPlainText(edit);
    QVERIFY(DocumentCodec::saveAtomically(path, R"({"v":2})", nullptr));
    QTimer timer;
    int confirmations = 0;
    bool wrote = false;
    connect(&timer, &QTimer::timeout, &window, [&] {
        auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget());
        if (!box) { return; }
        if (auto *reload = box->findChild<QPushButton *>(QStringLiteral("reloadLocalDocument"))) {
            reload->click();
        } else if (auto *discard = box->button(QMessageBox::Discard)) {
            ++confirmations;
            if (confirmations == 1) { box->reject(); return; }
            wrote = confirmations == 2 ? QFile::remove(path) : DocumentCodec::saveAtomically(path, latest, nullptr);
            discard->click();
        } else {
            box->reject();
        }
    });
    timer.start(10);
    for (int attempt = 1; attempt <= 2; ++attempt) {
        window.saveDocument();
        QCOMPARE(confirmations, attempt);
        QVERIFY(window.m_dirty);
        QCOMPARE(window.m_codeEditor->toPlainText(), edit);
        QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(base));
    }
    QVERIFY(wrote);
    QVERIFY(DocumentCodec::saveAtomically(path, R"({"v":2})", nullptr));
    window.saveDocument();
    QCOMPARE(confirmations, 3);
    QVERIFY(wrote);
    QVERIFY(!window.m_dirty);
    QCOMPARE(window.m_codeEditor->toPlainText(), QString::fromUtf8(latest));
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(latest));
    window.m_codeEditor->setPlainText(edit);
    window.saveDocument();
    QVERIFY(!window.m_dirty);
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(edit.toUtf8()));
}

void EditorUiTests::localSaveChecksRevision()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    const auto name = QStringLiteral("app.json");
    const auto path = project.filePath(name);
    const QByteArray original(R"({"name":"one"})");
    const QByteArray external(R"({"name":"two"})");
    const QString edited = QStringLiteral(R"({"name":"our change"})");
    MainWindow window(nullptr, false);
    window.m_currentProjectPath = project.path();
    window.loadDocument(name, original, DocumentCodec::sha256(original));
    window.m_codeEditor->setPlainText(edited);
    QVERIFY(DocumentCodec::saveAtomically(path, external, nullptr));
    QTimer timer;
    int warnings = 0;
    connect(&timer, &QTimer::timeout, &window, [&] {
        if (auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
            ++warnings;
            box->reject();
        }
    });
    timer.start(10);
    window.saveDocument();
    QByteArray disk;
    QString error;
    QVERIFY(DocumentCodec::readLocal(path, disk, error));
    QCOMPARE(disk, external);
    QCOMPARE(warnings, 1);
    QVERIFY(window.m_dirty);
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(original));
    QCOMPARE(window.m_codeEditor->toPlainText(), edited);
    QVERIFY(QFile::remove(path));
    window.saveDocument();
    QCOMPARE(warnings, 2);
    QVERIFY(!QFileInfo::exists(path));
    QVERIFY(window.m_dirty);
    QVERIFY(DocumentCodec::saveAtomically(path, original, nullptr));
    window.saveDocument();
    QCOMPARE(warnings, 2);
    QVERIFY(!window.m_dirty);
    QVERIFY(DocumentCodec::readLocal(path, disk, error));
    QCOMPARE(disk, edited.toUtf8());
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(disk));
}

void EditorUiTests::invalidLocalInputPreservesDocument()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    MainWindow window(nullptr, false);
    window.m_currentProjectPath = project.path();
    window.populateLocalDocuments(project.path());
    window.m_documents->setCurrentItem(window.m_documents->topLevelItem(0)->child(0));
    const QString previous = QStringLiteral("config/notes.json");
    window.loadDocument(previous, QByteArray("{}"), QStringLiteral("previous"));
    const auto path = project.filePath(QStringLiteral("app.json"));
    for (const auto &input : {QByteArray::fromHex("7b22ff223a317d"), QByteArray::fromHex("efbbbf7b7d"),
                              QByteArray(16 * 1024 * 1024 + 1, ' ')}) {
        QVERIFY(DocumentCodec::saveAtomically(path, input, nullptr));
        QString diagnostic;
        QTimer timer;
        connect(&timer, &QTimer::timeout, &window, [&] {
            if (auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
                diagnostic = box->text();
                box->accept();
            }
        });
        timer.start(10);
        window.openSelectedDocument();
        QVERIFY(!diagnostic.isEmpty());
        QCOMPARE(window.m_currentDocument, previous);
        QCOMPARE(window.m_currentSha256, QStringLiteral("previous"));
        QCOMPARE(window.m_codeEditor->toPlainText(), QStringLiteral("{}"));
    }
    const auto valid = QStringLiteral("{\"name\":\"İzmir\"}").toUtf8();
    QVERIFY(DocumentCodec::saveAtomically(path, valid, nullptr));
    window.openSelectedDocument();
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(valid));
    QCOMPARE(window.m_codeEditor->toPlainText().toUtf8(), valid);
}

void EditorUiTests::duplicateMembersKeepOriginalCode()
{
    QTemporaryDir project;
    QVERIFY(project.isValid());
    const QString path = QStringLiteral("app.json");
    const QByteArray original("{}");
    QVERIFY(DocumentCodec::saveAtomically(project.filePath(path), original, nullptr));
    MainWindow window(nullptr, false);
    window.m_currentProjectPath = project.path();
    window.loadDocument(path, original, DocumentCodec::sha256(original));
    const QString input = QStringLiteral(R"({"nested":[{"key":1,"key":2}]})");
    window.m_codeEditor->setPlainText(input);
    for (const bool switchMode : {true, false}) {
        QString diagnostic;
        QTimer timer;
        connect(&timer, &QTimer::timeout, &window, [&] {
            if (auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
                diagnostic = box->text();
                box->accept();
            }
        });
        timer.start(10);
        if (switchMode) { window.m_visualButton->click(); }
        else { window.saveDocument(); }
        QVERIFY(!window.m_visualButton->isChecked());
        QVERIFY(diagnostic.contains(QStringLiteral("Duplicate")));
        QCOMPARE(window.m_workspace->currentWidget(), window.m_codeEditor);
        QCOMPARE(window.m_codeEditor->toPlainText(), input);
        QVERIFY(window.m_dirty);
        QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(original));
        QFile file(project.filePath(path));
        QVERIFY(file.open(QIODevice::ReadOnly));
        QCOMPARE(file.readAll(), original);
    }
}

void EditorUiTests::repeatedVisualModePreservesEdits()
{
    MainWindow window(nullptr, false);
    window.loadDocument(QStringLiteral("config/resources.json"), QByteArray(R"({"resources":[{"path":"items","auto_create":false}]})"), QStringLiteral("revision"));
    window.showVisualMode();
    auto *tree = window.m_visualDesigner->findChild<QTreeWidget *>(QStringLiteral("designerCanvas"));
    tree->setCurrentItem(tree->topLevelItem(0)->child(0));
    auto *value = propertyValue(window.m_visualDesigner, QStringLiteral("path"));
    QVERIFY(value != nullptr);
    value->setText(QStringLiteral("orders"));
    const auto edited = window.m_visualDesigner->document();
    window.showVisualMode();
    QCOMPARE(window.m_visualDesigner->document(), edited);
    QVERIFY(window.m_dirty);
    window.showCodeMode();
    window.showVisualMode();
    QCOMPARE(window.m_visualDesigner->document(), edited);
}

void EditorUiTests::visualUndoByteLimit()
{
    VisualDesigner designer;
    designer.setDocument(QJsonObject{
        {QStringLiteral("payload"), QString(5 * 1024 * 1024, u'x')},
        {QStringLiteral("resources"), QJsonArray{QJsonObject{{QStringLiteral("path"), QStringLiteral("start")}}}}});
    auto *tree = designer.findChild<QTreeWidget *>(QStringLiteral("designerCanvas"));
    tree->setCurrentItem(tree->topLevelItem(1)->child(0));
    auto *undo = designer.findChild<QPushButton *>(QStringLiteral("visualUndo"));
    auto *redo = designer.findChild<QPushButton *>(QStringLiteral("visualRedo"));
    for (int i = 1; i <= 5; ++i) {
        auto *value = propertyValue(&designer, QStringLiteral("path"));
        QVERIFY(value);
        value->setText(QString::number(i));
    }
    // Only three snapshots fit in 16 MiB, including the current document.
    designer.undo();
    designer.undo();
    QVERIFY(!undo->isEnabled());
    QVERIFY(!undo->toolTip().isEmpty());
    QVERIFY(tree->currentItem());
    QCOMPARE(tree->currentItem()->text(0), QStringLiteral("3"));
    designer.redo();
    QCOMPARE(tree->currentItem()->text(0), QStringLiteral("4"));
    propertyValue(&designer, QStringLiteral("path"))->setText(QStringLiteral("new"));
    QVERIFY(!redo->isEnabled());
    designer.undo();
    designer.undo();
    QCOMPARE(tree->currentItem()->text(0), QStringLiteral("3"));
    designer.resetHistory();
    QVERIFY(undo->toolTip().isEmpty());
    QVERIFY(!redo->isEnabled());
}

void EditorUiTests::visualUndoHistoryBelongsToDocument()
{
    MainWindow window(nullptr, false);
    window.loadDocument(QStringLiteral("config/first.json"), QByteArray(R"({"name":"Original"})"), QStringLiteral("first"));
    window.showVisualMode();
    propertyValue(window.m_visualDesigner, QStringLiteral("name"))->setText(QStringLiteral("Changed"));
    window.showCodeMode();
    window.showVisualMode();
    window.m_visualDesigner->undo();
    QCOMPARE(window.m_visualDesigner->document().value(QStringLiteral("name")).toString(), QStringLiteral("Original"));
    window.m_visualDesigner->redo();
    // Identical contents in another document must not retain the first file's undo history.
    window.loadDocument(QStringLiteral("config/second.json"), QByteArray(R"({"name":"Changed"})"), QStringLiteral("second"));
    window.showVisualMode();
    window.m_visualDesigner->undo();
    QCOMPARE(window.m_visualDesigner->document().value(QStringLiteral("name")).toString(), QStringLiteral("Changed"));
    QVERIFY(!window.m_dirty);
    QVERIFY(!window.m_visualDesigner->findChild<QPushButton *>(QStringLiteral("visualUndo"))->isEnabled());
}

void EditorUiTests::localProjectRefreshPreservesDocumentAndSelection()
{
    QTemporaryDir workspace;
    QVERIFY(workspace.isValid());
    for (const auto &name : {QStringLiteral("Alpha"), QStringLiteral("Beta")}) {
        const auto path = workspace.filePath(name);
        QVERIFY(QDir().mkpath(path + QStringLiteral("/config")));
        QVERIFY(DocumentCodec::saveAtomically(path + QStringLiteral("/app.json"), QByteArray("{}"), nullptr));
    }
    MainWindow window(nullptr, false);
    window.populateLocalProjects(workspace.path());
    QVERIFY(window.m_documents->topLevelItemCount() > 0);
    window.populateLocalProjects(workspace.path());
    // Refreshing the same project used to clear the tree and then skip repopulating it.
    QVERIFY(window.m_documents->topLevelItemCount() > 0);
    window.m_projects->setCurrentRow(1);
    QCOMPARE(window.m_currentProject, QStringLiteral("Beta"));
    window.loadDocument(QStringLiteral("app.json"), QByteArray("{}"), QStringLiteral("beta"));
    window.m_codeEditor->setPlainText(QStringLiteral("{\"unsaved\":true}"));
    QVERIFY(DocumentCodec::saveAtomically(workspace.filePath(QStringLiteral("Beta/config/new.json")), QByteArray("{}"), nullptr));
    // No discard prompt is appropriate when the selected project is only being refreshed.
    bool prompted = false;
    QTimer closePrompt;
    connect(&closePrompt, &QTimer::timeout, [&] {
        if (auto *box = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) {
            prompted = true;
            box->done(QMessageBox::Cancel);
        }
    });
    closePrompt.start(10);
    window.populateLocalProjects(workspace.path());
    QVERIFY(!prompted);
    QCOMPARE(window.m_projects->currentItem()->text(), QStringLiteral("Beta"));
    QCOMPARE(window.m_currentProject, QStringLiteral("Beta"));
    QCOMPARE(window.m_currentDocument, QStringLiteral("app.json"));
    QCOMPARE(window.m_codeEditor->toPlainText(), QStringLiteral("{\"unsaved\":true}"));
    QVERIFY(window.m_dirty);
    QCOMPARE(window.m_documents->topLevelItem(1)->childCount(), 1);
}

void EditorUiTests::mismatchedSaveDigestKeepsBase()
{
    MainWindow window(nullptr, false);
    const QSignalBlocker signalsBlocked(window.m_api);
    window.m_remoteMode = true;
    window.m_currentProject = QStringLiteral("Alpha");
    const QByteArray base(R"({"v":1})");
    const auto original = DocumentCodec::sha256(base);
    window.loadDocument(QStringLiteral("app.json"), base, original);
    window.m_codeEditor->setPlainText(QStringLiteral(R"({"v":2})"));
    window.m_pendingSaveProject = window.m_currentProject;
    window.m_pendingSaveDocument = window.m_currentDocument;
    window.m_pendingSaveDigest = DocumentCodec::sha256(window.currentEditorBytes());
    window.handleApiJson(QStringLiteral("save:Alpha:app.json"), {{QStringLiteral("sha256"), QString(64, u'f')}});
    QVERIFY(window.m_pendingSaveDocument.isEmpty());
    QCOMPARE(window.m_currentSha256, original);
    QCOMPARE(window.m_baseBytes, base);
    QVERIFY(window.m_dirty);
}

void EditorUiTests::remoteSavesRemainSerialized()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    int puts = 0;
    server.respond = [&puts](const QByteArray &request) {
        if (!request.startsWith("PUT ")) { return WorkspaceServer::Response{}; }
        ++puts;
        const auto body = QJsonDocument::fromJson(request.mid(request.indexOf("\r\n\r\n") + 4)).object();
        const auto digest = DocumentCodec::sha256(body.value(QStringLiteral("content")).toString().toUtf8());
        return WorkspaceServer::Response{QJsonDocument(QJsonObject{{QStringLiteral("sha256"), digest}}).toJson(), QByteArray("200 OK"), 100};
    };
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    window.m_remoteMode = true;
    window.m_policyReadOnly = false;
    window.m_currentProject = QStringLiteral("Alpha");
    const QByteArray first(R"({"name":"Alpha"})");
    window.loadDocument(QStringLiteral("app.json"), first, QStringLiteral("alpha-original"));
    window.setDirty(true);
    window.saveDocument();
    QVERIFY(!window.m_saveAction->isEnabled());
    window.m_currentProject = QStringLiteral("Beta");
    window.loadDocument(QStringLiteral("app.json"), QByteArray(R"({"name":"Beta"})"), QStringLiteral("beta-original"));
    window.setDirty(true);
    window.updatePolicyPanel();
    QVERIFY(!window.m_saveAction->isEnabled());
    window.saveDocument(); // Direct invocation must also respect the in-flight save.
    window.handleApiJson(QStringLiteral("save:Unrelated:app.json"), {{QStringLiteral("sha256"), QStringLiteral("unrelated")}});
    QCOMPARE(window.m_pendingSaveProject, QStringLiteral("Alpha"));
    QVERIFY(waitUntil([&] { return window.m_pendingSaveProject.isEmpty(); }));
    QCOMPARE(puts, 1);
    QCOMPARE(window.m_currentSha256, QStringLiteral("beta-original"));
    QCOMPARE(window.m_baseBytes, QByteArray(R"({"name":"Beta"})"));
    QVERIFY(window.m_dirty);
    QVERIFY(window.m_saveAction->isEnabled());
    window.saveDocument();
    window.m_codeEditor->setPlainText(QStringLiteral("{\"name\":\"Beta newer edit\"}"));
    QVERIFY(waitUntil([&] { return window.m_pendingSaveProject.isEmpty(); }));
    QCOMPARE(puts, 2);
    QCOMPARE(window.m_currentSha256, DocumentCodec::sha256(QByteArray(R"({"name":"Beta"})")));
    QCOMPARE(window.m_baseBytes, QByteArray(R"({"name":"Beta"})"));
    QVERIFY(window.m_pendingSaveBytes.isEmpty());
    QVERIFY(window.m_dirty);
}

void EditorUiTests::expiredSessionPreservesEdits_data()
{
    QTest::addColumn<bool>("saving");
    QTest::newRow("read") << false;
    QTest::newRow("write") << true;
}

void EditorUiTests::expiredSessionPreservesEdits()
{
    QFETCH(bool, saving);
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    server.respond = [](const QByteArray &) {
        return WorkspaceServer::Response{QByteArray(R"({"detail":"Session expired"})"), QByteArray("401 Unauthorized"), 20};
    };
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    window.m_remoteMode = true;
    window.m_policyReadOnly = false;
    window.m_policyGraphs = true;
    window.m_currentProject = QStringLiteral("Alpha");
    window.m_validateAction->setEnabled(true);
    window.loadDocument(QStringLiteral("app.json"), QByteArray("{}"), QStringLiteral("base"));
    window.setDirty(true);
    QTimer dismiss;
    connect(&dismiss, &QTimer::timeout, [] {
        if (auto *dialog = qobject_cast<QMessageBox *>(QApplication::activeModalWidget())) { dialog->reject(); }
    });
    dismiss.start(10);
    if (saving) {
        window.saveDocument();
    } else {
        window.m_pendingOpenOperation = QStringLiteral("document:Alpha:config/another.json");
        window.m_api->fetchDocument(QStringLiteral("Alpha"), QStringLiteral("config/another.json"));
    }
    const auto edited = QStringLiteral(R"({"name":"still editing"})");
    window.m_codeEditor->setPlainText(edited);
    QVERIFY(waitUntil([&] { return window.m_sessionExpired; }));
    QVERIFY(!window.m_api->isConfigured());
    QVERIFY(window.m_pendingSaveDocument.isEmpty());
    QVERIFY(window.m_pendingOpenOperation.isEmpty());
    QVERIFY(!window.m_projects->isEnabled());
    QVERIFY(!window.m_documents->isEnabled());
    QVERIFY(!window.m_validateAction->isEnabled());
    QVERIFY(!window.m_saveAction->isEnabled());
    QVERIFY(window.m_policyReadOnly);
    QCOMPARE(window.m_codeEditor->toPlainText(), edited);
    QCOMPARE(window.m_currentSha256, QStringLiteral("base"));
    QVERIFY(window.m_dirty);

    server.respond = [](const QByteArray &) { return WorkspaceServer::Response{}; };
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    deliver(*window.m_api, QStringLiteral("auth-login"), {});
    QVERIFY(window.m_projects->isEnabled());
    QVERIFY(window.m_documents->isEnabled());
    QVERIFY(window.m_validateAction->isEnabled());
    QVERIFY(!window.m_saveAction->isEnabled());
    deliver(*window.m_api, QStringLiteral("capabilities:Alpha"), {{QStringLiteral("read_only"), false}});
    QVERIFY(window.m_saveAction->isEnabled());
    QTest::qWait(100);
    QCOMPARE(window.m_codeEditor->toPlainText(), edited);
    QCOMPARE(window.m_currentSha256, QStringLiteral("base"));
    QVERIFY(window.m_dirty);
    int mutations = 0;
    for (const auto &request : server.requests) {
        if (request.startsWith("PUT ")) { ++mutations; }
    }
    QCOMPARE(mutations, saving ? 1 : 0);
}

void EditorUiTests::failedRemoteSaveAllowsRetry()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    server.respond = [](const QByteArray &) {
        return WorkspaceServer::Response{QByteArray(R"({"detail":"Rejected"})"), QByteArray("422 Unprocessable Entity"), 0};
    };
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    window.m_remoteMode = true;
    window.m_policyReadOnly = false;
    window.m_currentProject = QStringLiteral("Alpha");
    window.loadDocument(QStringLiteral("app.json"), QByteArray("{}"), QStringLiteral("original"));
    window.setDirty(true);
    QTimer closePrompt;
    connect(&closePrompt, &QTimer::timeout, [] {
        if (auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget())) { dialog->reject(); }
    });
    closePrompt.start(10);
    window.saveDocument();
    QVERIFY(waitUntil([&] { return !server.requests.isEmpty() && window.m_saveAction->isEnabled(); }));
    QVERIFY(window.m_pendingSaveProject.isEmpty());
    QVERIFY(window.m_pendingSaveDocument.isEmpty());
    QVERIFY(window.m_dirty);
    QCOMPARE(window.m_currentSha256, QStringLiteral("original"));
}

void EditorUiTests::remoteSaveRevisionCheckBlocksNewWrites_data()
{
    QTest::addColumn<int>("status");
    QTest::newRow("conflict") << 409;
    QTest::newRow("uncertain-timeout") << 0;
}

void EditorUiTests::remoteSaveRevisionCheckBlocksNewWrites()
{
    QFETCH(int, status);
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    const QByteArray submitted(R"({"name":"submitted"})");
    const auto revision = DocumentCodec::sha256(submitted);
    server.respond = [&](const QByteArray &) {
        return WorkspaceServer::Response{QJsonDocument(QJsonObject{
            {QStringLiteral("path"), QStringLiteral("app.json")},
            {QStringLiteral("content"), QString::fromUtf8(submitted)},
            {QStringLiteral("sha256"), revision}}).toJson(), QByteArray("200 OK"), 100};
    };
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    window.m_remoteMode = true;
    window.m_policyReadOnly = false;
    window.m_currentProject = QStringLiteral("Alpha");
    window.loadDocument(QStringLiteral("app.json"), submitted, QStringLiteral("original"));
    window.m_pendingSaveProject = window.m_currentProject;
    window.m_pendingSaveDocument = window.m_currentDocument;
    window.m_pendingSaveDigest = revision;
    // Drive the request-failure callback while the revision GET is delayed.
    window.handleApiError(QStringLiteral("save:Alpha:app.json"), status, QStringLiteral("Save failed"),
                          status == 409 ? QStringLiteral("conflict") : QStringLiteral("timeout"), {}, status == 0);
    window.updatePolicyPanel();
    QVERIFY(!window.m_saveAction->isEnabled());
    window.saveDocument();
    window.m_codeEditor->setPlainText(QStringLiteral("{\"name\":\"newer unsaved edit\"}"));
    bool reviewed = false;
    QTimer reviewConflict;
    connect(&reviewConflict, &QTimer::timeout, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (dialog == nullptr) { return; }
        for (auto *button : dialog->findChildren<QPushButton *>()) {
            if (button->text() == QStringLiteral("Use local on next save")) {
                reviewed = true;
                button->click();
                return;
            }
        }
        dialog->reject();
    });
    reviewConflict.start(10);
    QVERIFY(waitUntil([&] { return window.m_pendingSaveProject.isEmpty(); }));
    QCOMPARE(server.requests.size(), 1);
    QVERIFY(server.requests.first().startsWith("GET "));
    QCOMPARE(reviewed, status == 409);
    QCOMPARE(window.m_currentSha256, revision);
    QCOMPARE(window.m_baseBytes, submitted);
    QVERIFY(window.m_dirty);
    QVERIFY(window.m_codeEditor->toPlainText().contains(QStringLiteral("newer unsaved edit")));
    QVERIFY(window.m_saveAction->isEnabled());
}

void EditorUiTests::canceledRemoteSaveReleasesPendingState()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    server.respond = [](const QByteArray &) {
        return WorkspaceServer::Response{QByteArray("{}"), QByteArray("200 OK"), 1000};
    };
    MainWindow window(nullptr, false);
    QString error;
    QVERIFY(window.m_api->configure(server.url(), TestSession, true, &error));
    window.m_remoteMode = true;
    window.m_policyReadOnly = false;
    window.m_currentProject = QStringLiteral("Alpha");
    window.loadDocument(QStringLiteral("app.json"), QByteArray("{}"), QStringLiteral("original"));
    window.setDirty(true);
    window.saveDocument();
    QVERIFY(waitUntil([&] { return !server.requests.isEmpty(); }));
    window.m_api->cancelActiveRequests();
    QVERIFY(waitUntil([&] { return window.m_pendingSaveDocument.isEmpty(); }));
    QVERIFY(window.m_saveAction->isEnabled());
    QVERIFY(window.m_dirty);
    QCOMPARE(window.m_currentSha256, QStringLiteral("original"));
}

void EditorUiTests::repeatedGraphModePreservesEdits()
{
    MainWindow window(nullptr, false);
    window.loadDocument(QStringLiteral("graphs/first.forgegraph.json"), DocumentCodec::prettyJson(NodeGraphEditor::starterDocument(QStringLiteral("config/first.json"))), QStringLiteral("first"));
    auto edited = window.m_graphEditor->document();
    edited.insert(QStringLiteral("target_document"), QStringLiteral("config/changed.json"));
    QString error;
    QVERIFY(window.m_graphEditor->setDocument(edited, &error));
    window.showGraphMode();
    QCOMPARE(window.m_graphEditor->document(), edited);
}

void EditorUiTests::openingDocumentDoesNotSerializePreviousMode()
{
    MainWindow window(nullptr, false);
    window.loadDocument(QStringLiteral("config/first.json"), QByteArray(R"({"resources":[{"path":"first"}]})"), QStringLiteral("first"));
    window.showVisualMode();
    window.loadDocument(QStringLiteral("config/second.json"), QByteArray(R"({"resources":[{"path":"second"}]})"), QStringLiteral("second"));
    QVERIFY(window.m_codeEditor->toPlainText().contains(QStringLiteral("second")));
    window.loadDocument(QStringLiteral("graphs/first.forgegraph.json"), DocumentCodec::prettyJson(NodeGraphEditor::starterDocument(QStringLiteral("config/first.json"))), QStringLiteral("first"));
    window.loadDocument(QStringLiteral("graphs/second.forgegraph.json"), DocumentCodec::prettyJson(NodeGraphEditor::starterDocument(QStringLiteral("config/second.json"))), QStringLiteral("second"));
    QCOMPARE(window.m_graphEditor->document().value(QStringLiteral("target_document")).toString(), QStringLiteral("config/second.json"));
}

void EditorUiTests::visualPropertyTypesAndPalette()
{
    VisualDesigner designer;
    designer.setDocument(QJsonObject{{QStringLiteral("resources"), QJsonArray{QJsonObject{{QStringLiteral("path"), QStringLiteral("items")}, {QStringLiteral("auto_create"), false}}}}});
    auto *tree = designer.findChild<QTreeWidget *>(QStringLiteral("designerCanvas"));
    tree->setCurrentItem(tree->topLevelItem(0)->child(0));
    propertyValue(&designer, QStringLiteral("path"))->setText(QStringLiteral("123"));
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().first().toObject().value(QStringLiteral("path")).type(), QJsonValue::String);
    QCOMPARE(tree->currentItem()->text(0), QStringLiteral("123"));
    QSignalSpy errors(&designer, &VisualDesigner::statusMessage);
    propertyValue(&designer, QStringLiteral("auto_create"))->setText(QStringLiteral("invalid"));
    QCOMPARE(errors.size(), 1);
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().first().toObject().value(QStringLiteral("auto_create")).toBool(), false);
    auto *palette = designer.findChild<QListWidget *>(QStringLiteral("componentPalette"));
    designer.setDocument(QJsonObject{{QStringLiteral("resources"), QStringLiteral("preserve me")}});
    palette->itemDoubleClicked(palette->item(0));
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toString(), QStringLiteral("preserve me"));
    designer.setDocument(QJsonObject{});
    palette->itemDoubleClicked(palette->item(0));
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().size(), 1);
}

void EditorUiTests::visualPreservesLargeIntegers()
{
    VisualDesigner designer;
    const auto original = QJsonDocument::fromJson(QByteArray("{\"id\":9223372036854775807,\"negative\":-9223372036854775808,\"ratio\":0.125}")).object();
    designer.setDocument(original);
    QCOMPARE(propertyValue(&designer, QStringLiteral("id"))->text(), QStringLiteral("9223372036854775807"));
    QCOMPARE(propertyValue(&designer, QStringLiteral("negative"))->text(), QStringLiteral("-9223372036854775808"));
    QCOMPARE(propertyValue(&designer, QStringLiteral("ratio"))->text(), QStringLiteral("0.125"));
    propertyValue(&designer, QStringLiteral("id"))->setText(QStringLiteral("9007199254740993"));
    QCOMPARE(designer.document().value(QStringLiteral("id")).toInteger(), qint64(9007199254740993LL));
    designer.undo();
    QCOMPARE(designer.document(), original);
    designer.redo();
    QCOMPARE(propertyValue(&designer, QStringLiteral("id"))->text(), QStringLiteral("9007199254740993"));
}

void EditorUiTests::visualRejectsMultiplePropertyValues()
{
    VisualDesigner designer;
    const QJsonObject original{{QStringLiteral("enabled"), true}, {QStringLiteral("count"), 5}};
    designer.setDocument(original);
    QSignalSpy errors(&designer, &VisualDesigner::statusMessage);
    propertyValue(&designer, QStringLiteral("enabled"))->setText(QStringLiteral("false,\"extra\":42"));
    QCOMPARE(designer.document(), original);
    QCOMPARE(errors.size(), 1);
    propertyValue(&designer, QStringLiteral("count"))->setText(QStringLiteral("3,\"value\":7"));
    QCOMPARE(designer.document(), original);
    QCOMPARE(errors.size(), 2);
    propertyValue(&designer, QStringLiteral("count"))->setText(QStringLiteral("3,7"));
    QCOMPARE(designer.document(), original);
    QCOMPARE(errors.size(), 3);
    propertyValue(&designer, QStringLiteral("enabled"))->setText(QStringLiteral(" false "));
    QVERIFY(!designer.document().value(QStringLiteral("enabled")).toBool());
}

void EditorUiTests::visualNestedEditsUndoAndReorder()
{
    VisualDesigner designer;
    const QJsonObject original{{QStringLiteral("resources"), QJsonArray{QJsonObject{
        {QStringLiteral("path"), QStringLiteral("items")},
        {QStringLiteral("columns"), QJsonObject{{QStringLiteral("price"), 10.5}}},
        {QStringLiteral("allowed_actions"), QJsonArray{QStringLiteral("read"), QStringLiteral("list")}}}}},
        {QStringLiteral("name"), QStringLiteral("Original")}};
    designer.setDocument(original);
    auto *tree = designer.findChild<QTreeWidget *>(QStringLiteral("designerCanvas"));
    auto *resource = tree->topLevelItem(1)->child(0);
    tree->setCurrentItem(resource->child(1)); // columns object (keys are sorted)
    propertyValue(&designer, QStringLiteral("price"))->setText(QStringLiteral("19.25"));
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().first().toObject().value(QStringLiteral("columns")).toObject().value(QStringLiteral("price")).toDouble(), 19.25);
    designer.undo();
    QCOMPARE(designer.document(), original);
    designer.redo();
    resource = tree->topLevelItem(1)->child(0);
    tree->setCurrentItem(resource->child(0)->child(0)); // first scalar array item
    propertyValue(&designer, QStringLiteral("Value"))->setText(QStringLiteral("delete"));
    designer.moveSelectionDown();
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().first().toObject().value(QStringLiteral("allowed_actions")).toArray(), (QJsonArray{QStringLiteral("list"), QStringLiteral("delete")}));
    tree->setCurrentItem(tree->topLevelItem(1)->child(0));
    designer.duplicateSelection();
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().at(1).toObject().value(QStringLiteral("path")).toString(), QStringLiteral("items-2"));
    designer.removeSelection();
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().size(), 1);
    designer.undo();
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().size(), 2);
    designer.findChild<QPushButton *>(QStringLiteral("visualRoot"))->click();
    propertyValue(&designer, QStringLiteral("name"))->setText(QStringLiteral("Changed"));
    QCOMPARE(designer.document().value(QStringLiteral("name")).toString(), QStringLiteral("Changed"));
    QVERIFY(!designer.findChild<QPushButton *>(QStringLiteral("visualRedo"))->isEnabled());
    auto *palette = designer.findChild<QListWidget *>(QStringLiteral("componentPalette"));
    palette->itemDoubleClicked(palette->item(0));
    QCOMPARE(designer.document().value(QStringLiteral("resources")).toArray().last().toObject().value(QStringLiteral("path")).toString(), QStringLiteral("items-3"));
    designer.findChild<QLineEdit *>(QStringLiteral("componentSearch"))->setText(QStringLiteral("Realtime"));
    QVERIFY(palette->item(0)->isHidden());
    QVERIFY(!palette->item(3)->isHidden());
    designer.findChild<QLineEdit *>(QStringLiteral("structureSearch"))->setText(QStringLiteral("19.25"));
    QVERIFY(tree->topLevelItem(0)->isHidden());
    QVERIFY(!tree->topLevelItem(1)->isHidden());
}

void EditorUiTests::visualStructuredAndNewPropertyDialogs()
{
    VisualDesigner designer;
    designer.setDocument({{QStringLiteral("settings"), QJsonObject{{QStringLiteral("enabled"), true}}}});
    auto *table = designer.findChild<QTableWidget *>(QStringLiteral("propertyTable"));
    bool corrected = false;
    QTimer::singleShot(0, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (dialog == nullptr) { return; }
        auto *editor = dialog->findChild<QPlainTextEdit *>(QStringLiteral("structuredPropertyEditor"));
        auto *buttons = dialog->findChild<QDialogButtonBox *>();
        editor->setPlainText(QStringLiteral("[]")); // mismatched type must stay in the dialog
        buttons->button(QDialogButtonBox::Save)->click();
        corrected = dialog->isVisible() && editor->toPlainText() == QStringLiteral("[]");
        editor->setPlainText(QStringLiteral("{\"enabled\":false,\"nested\":[1,\"two\"]}"));
        buttons->button(QDialogButtonBox::Save)->click();
    });
    table->cellDoubleClicked(0, 1);
    QVERIFY(corrected);
    QCOMPARE(designer.document().value(QStringLiteral("settings")).toObject().value(QStringLiteral("enabled")).toBool(), false);
    bool duplicateRejected = false;
    QTimer::singleShot(0, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (dialog == nullptr) { return; }
        auto *name = dialog->findChild<QLineEdit *>(QStringLiteral("newPropertyName"));
        auto *type = dialog->findChild<QComboBox *>(QStringLiteral("newPropertyType"));
        auto *buttons = dialog->findChild<QDialogButtonBox *>();
        name->setText(QStringLiteral("settings"));
        buttons->button(QDialogButtonBox::Ok)->click();
        duplicateRejected = dialog->isVisible();
        name->setText(QStringLiteral("newCount"));
        type->setCurrentIndex(1);
        buttons->button(QDialogButtonBox::Ok)->click();
    });
    designer.findChild<QPushButton *>(QStringLiteral("visualAddProperty"))->click();
    QVERIFY(duplicateRejected);
    QVERIFY(designer.document().value(QStringLiteral("newCount")).isDouble());
    const auto row = propertyValue(&designer, QStringLiteral("newCount"))->row();
    table->setCurrentCell(row, 0);
    designer.findChild<QPushButton *>(QStringLiteral("visualRemoveProperty"))->click();
    QVERIFY(!designer.document().contains(QStringLiteral("newCount")));
    designer.undo();
    QVERIFY(designer.document().contains(QStringLiteral("newCount")));
}

void EditorUiTests::spacesExplainAvailabilityAndKeepComposerVisible()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    ApiClient api;
    QString error;
    QVERIFY(api.configureServer(server.url(), true, &error));
    TeamWorkspace team(&api);
    auto *tabs = team.findChild<QTabWidget *>(QStringLiteral("teamTabs"));
    auto *availability = team.findChild<QLabel *>(QStringLiteral("spaceAvailability"));
    auto *retry = team.findChild<QPushButton *>(QStringLiteral("retrySpacesConnection"));
    QVERIFY(tabs->isTabEnabled(0));
    QVERIFY(availability->text().contains(QStringLiteral("Sign in")));
    QVERIFY(api.setSessionToken(TestSession, &error));
    team.setCapabilities({});
    QVERIFY(availability->text().contains(QStringLiteral("Loading")));
    team.setAvailabilityError(QStringLiteral("HTTP 503 temporarily unavailable"));
    QVERIFY(availability->text().contains(QStringLiteral("503")));
    QSignalSpy retries(&team, &TeamWorkspace::retryConnectionRequested);
    retry->click();
    QCOMPARE(retries.size(), 1);
    auto disabled = capabilities({QStringLiteral("*")});
    disabled.insert(QStringLiteral("collaboration"), false);
    team.setCapabilities(disabled);
    QVERIFY(availability->text().contains(QStringLiteral("EDITOR_COLLABORATION_ENABLED")));
    QVERIFY(tabs->isTabEnabled(0));
    team.setCapabilities({{QStringLiteral("api_version"), 1}});
    QVERIFY(availability->text().contains(QStringLiteral("Update")));
    team.setCapabilities(capabilities({QStringLiteral("*")}));
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    auto *composer = team.findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    QVERIFY(composer->isEnabled());
    for (auto *button : team.findChildren<QPushButton *>()) {
        if (button->property("forgePermission") == QStringLiteral("calls.start")) { QVERIFY(button->isEnabled()); }
    }
    team.resize(760, 350);
    team.show();
    QTest::qWait(40);
    QVERIFY(composer->isVisible());
    QVERIFY(team.rect().contains(QRect(composer->mapTo(&team, QPoint(0, 0)), composer->size())));
    const auto actual = team.size();
    QVERIFY2(actual.height() <= 360, qPrintable(QStringLiteral("Team minimum height inflated to %1").arg(actual.height())));
    QVERIFY(team.findChild<QTreeWidget *>(QStringLiteral("attachmentList"))->isHidden());
    team.findChild<QPushButton *>(QStringLiteral("toggleSharedFiles"))->click();
    QVERIFY(team.findChild<QTreeWidget *>(QStringLiteral("attachmentList"))->isVisible());
}

void EditorUiTests::founderStartupRecoversCapabilityFailure()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    server.respond = [](const QByteArray &request) {
        if (request.startsWith("GET /__forge/editor/v1/capabilities?project=")) {
            return WorkspaceServer::Response{QJsonDocument(capabilities({QStringLiteral("*")})).toJson()};
        }
        if (request.startsWith("GET /__forge/editor/v1/capabilities ")) {
            return WorkspaceServer::Response{QByteArray("{\"detail\":\"temporarily unavailable\"}"), QByteArray("503 Service Unavailable")};
        }
        if (request.startsWith("GET /__forge/editor/v1/projects ")) {
            return WorkspaceServer::Response{QByteArray("{\"projects\":[{\"name\":\"Workspace\",\"directory\":\"Workspace\"}]}")};
        }
        if (request.startsWith("GET /__forge/editor/v1/areas?")) {
            return WorkspaceServer::Response{QJsonDocument(spaces()).toJson()};
        }
        return WorkspaceServer::Response{};
    };
    MainWindow window(nullptr, false);
    window.m_remoteMode = true;
    QString error;
    QVERIFY(window.m_api->configureServer(server.url(), true, &error));
    QVERIFY(window.m_api->setSessionToken(TestSession, &error));
    deliver(*window.m_api, QStringLiteral("auth-login"), {{QStringLiteral("profile"), QJsonObject{{QStringLiteral("username"), QStringLiteral("founder")}}}});
    QVERIFY(waitUntil([&] { return window.m_currentProject == QStringLiteral("Workspace"); }));
    auto *composer = window.m_teamWorkspace->findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    QVERIFY(waitUntil([&] { return composer->isEnabled(); }));
    QVERIFY(window.m_teamWorkspace->findChild<QTabWidget *>(QStringLiteral("teamTabs"))->isTabEnabled(0));
    QVERIFY(window.windowTitle().contains(QStringLiteral("v0.5.2")));
}

void EditorUiTests::cancelledProjectSelectionRestoresSelection()
{
    QTemporaryDir workspace;
    QVERIFY(workspace.isValid());
    for (const auto &name : {QStringLiteral("Alpha"), QStringLiteral("Beta")}) {
        QDir().mkpath(workspace.filePath(name));
        QFile file(workspace.filePath(name + QStringLiteral("/app.json")));
        QVERIFY(file.open(QIODevice::WriteOnly));
        file.write("{}");
    }
    MainWindow window(nullptr, false);
    window.populateLocalProjects(workspace.path());
    const auto original = window.m_currentProject;
    window.loadDocument(QStringLiteral("app.json"), QByteArray("{}"), QStringLiteral("initial"));
    window.setDirty(true);
    QTimer::singleShot(0, [] {
        for (auto *widget : QApplication::topLevelWidgets()) {
            if (auto *box = qobject_cast<QMessageBox *>(widget)) { box->done(QMessageBox::Cancel); }
        }
    });
    window.m_projects->setCurrentRow(1);
    QCOMPARE(window.m_currentProject, original);
    QCOMPARE(window.m_projects->currentItem()->text(), original);
    QVERIFY(window.m_dirty);
}

void EditorUiTests::staleDocumentResponsesAreIgnored()
{
    MainWindow window(nullptr, false);
    window.m_remoteMode = true;
    window.m_currentProject = QStringLiteral("Beta");
    window.m_pendingOpenOperation = QStringLiteral("document:Beta:app.json");
    const QJsonObject payload{{QStringLiteral("path"), QStringLiteral("app.json")}, {QStringLiteral("content"), QStringLiteral("{\"name\":\"Beta\"}")}};
    window.handleApiJson(QStringLiteral("document:Alpha:app.json"), payload);
    QVERIFY(window.m_currentDocument.isEmpty());
    window.handleApiJson(QStringLiteral("document:Beta:app.json"), payload);
    QCOMPARE(window.m_currentDocument, QStringLiteral("app.json"));
    window.m_codeEditor->setPlainText(QStringLiteral("{\"unsaved\":true}"));
    window.m_pendingOpenOperation = QStringLiteral("document:Beta:config/new.json");
    window.handleApiJson(window.m_pendingOpenOperation, payload);
    QVERIFY(window.m_codeEditor->toPlainText().contains(QStringLiteral("unsaved")));
    QVERIFY(window.m_dirty);
}

void EditorUiTests::workerRefreshRespectsPermissionsAndGlobalScope()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("profiles.read"), QStringLiteral("members.read"), QStringLiteral("areas.read"), QStringLiteral("messages.read")}));
    team.refreshAll();
    QVERIFY(waitUntil([&] { return (server.requests.size()) == (3); }));
    QCOMPARE(server.requests.size(), 3);
    bool requestedGlobalSpaces = false;
    for (const auto &request : server.requests) {
        QVERIFY(!request.contains("/roles "));
        QVERIFY(!request.contains("/audit?"));
        requestedGlobalSpaces = requestedGlobalSpaces || request.contains("/areas?project=*");
    }
    QVERIFY(requestedGlobalSpaces);
    auto *composer = team.findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    QVERIFY(!composer->isEnabled());
}

void EditorUiTests::failedMessagePreservesDraftAndPreventsDuplicatePosts()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    int posts = 0;
    server.respond = [&posts](const QByteArray &request) {
        if (request.startsWith("POST ") && request.contains("/messages ")) {
            ++posts;
            return posts == 1 ? WorkspaceServer::Response{QByteArray(R"({"detail":"Temporary failure"})"), QByteArray("503 Service Unavailable"), 60}
                              : WorkspaceServer::Response{QByteArray(R"({"id":"saved"})"), QByteArray("201 Created"), 60};
        }
        return WorkspaceServer::Response{};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("areas.read"), QStringLiteral("messages.read"), QStringLiteral("messages.write")}));
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    auto *composer = team.findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    composer->setPlainText(QStringLiteral("Keep this draft"));
    QSignalSpy failed(&api, &ApiClient::requestFailed);
    QSignalSpy acknowledged(&api, &ApiClient::jsonReceived);
    QVERIFY(QMetaObject::invokeMethod(&team, "sendMessage"));
    QVERIFY(QMetaObject::invokeMethod(&team, "sendMessage"));
    QVERIFY(waitUntil([&] { return (failed.size()) == (1); }));
    QCOMPARE(failed.size(), 1);
    QCOMPARE(posts, 1);
    QCOMPARE(composer->toPlainText(), QStringLiteral("Keep this draft"));
    QVERIFY(QMetaObject::invokeMethod(&team, "sendMessage"));
    composer->setPlainText(QStringLiteral("Newer unsent text"));
    QVERIFY(waitUntil([&] {
        for (const auto &record : acknowledged) {
            if (record.at(0).toString().startsWith(QStringLiteral("team-message:"))) { return true; }
        }
        return false;
    }));
    QCOMPARE(posts, 2);
    QCOMPARE(composer->toPlainText(), QStringLiteral("Newer unsent text"));
    QVERIFY(QMetaObject::invokeMethod(&team, "sendMessage"));
    QVERIFY(waitUntil([&] { return composer->toPlainText().isEmpty(); }));
    QCOMPARE(posts, 3);
    QVERIFY(composer->toPlainText().isEmpty());
}

void EditorUiTests::workspaceIgnoresStaleResponsesAndKeepsAreaDrafts()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    server.respond = [](const QByteArray &request) {
        if (request.contains("/areas?")) {
            return WorkspaceServer::Response{QJsonDocument(spaces()).toJson(QJsonDocument::Compact)};
        }
        return WorkspaceServer::Response{request.contains("/areas/beta/messages?")
            ? QJsonDocument(messages(QStringLiteral("correct area"))).toJson(QJsonDocument::Compact) : QByteArray("{}")};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("areas.read"), QStringLiteral("messages.read"), QStringLiteral("messages.write")}));
    team.setProject(QStringLiteral("Alpha"));
    deliver(api, QStringLiteral("team-areas:Alpha"), spaces());
    auto *areas = team.findChild<QListWidget *>(QStringLiteral("areaList"));
    auto *composer = team.findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    auto *messageList = team.findChild<ChatView *>(QStringLiteral("messageList"));
    composer->setPlainText(QStringLiteral("Alpha draft"));
    areas->setCurrentRow(1);
    composer->setPlainText(QStringLiteral("Beta draft"));
    deliver(api, QStringLiteral("team-messages:alpha"), messages(QStringLiteral("wrong area")));
    QCOMPARE(messageList->messageCount(), 0);
    QVERIFY(waitUntil([&] { return messageList->messageCount() == 1; }));
    QCOMPARE(messageList->messageAt(0).value(QStringLiteral("body")).toString(), QStringLiteral("correct area"));
    areas->setCurrentRow(0);
    QCOMPARE(composer->toPlainText(), QStringLiteral("Alpha draft"));
    deliver(api, QStringLiteral("team-areas:Alpha"), spaces());
    QCOMPARE(composer->toPlainText(), QStringLiteral("Alpha draft"));
    team.setProject(QStringLiteral("Beta"));
    deliver(api, QStringLiteral("team-areas:Alpha"), spaces());
    QCOMPARE(areas->count(), 0);
    deliver(api, QStringLiteral("team-notes:Alpha"), QJsonObject{{QStringLiteral("notes"), QJsonArray{QJsonObject{{QStringLiteral("title"), QStringLiteral("wrong project")}}}}});
    QCOMPARE(team.findChild<QTreeWidget *>(QStringLiteral("noteList"))->topLevelItemCount(), 0);
    deliver(api, QStringLiteral("team-attachments:alpha"), QJsonObject{{QStringLiteral("attachments"), QJsonArray{QJsonObject{}}}});
    QCOMPARE(team.findChild<QTreeWidget *>(QStringLiteral("attachmentList"))->topLevelItemCount(), 0);
}

void EditorUiTests::memberRevisionConflict()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    QList<QJsonObject> writes;
    int refreshes = 0;
    server.respond = [&](const QByteArray &request) {
        if (request.startsWith("PUT /__forge/editor/v1/members/worker ")) {
            writes.append(QJsonDocument::fromJson(request.mid(request.indexOf("\r\n\r\n") + 4)).object());
            return WorkspaceServer::Response{QByteArray(R"({"detail":"Changed"})"), QByteArray("409 Conflict")};
        }
        if (request.startsWith("GET /__forge/editor/v1/members ")) { ++refreshes; }
        return WorkspaceServer::Response{};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("members.read"), QStringLiteral("members.manage")}));
    const QString revision(64, u'a');
    const QJsonObject worker{{QStringLiteral("id"), QStringLiteral("worker")},
                             {QStringLiteral("display_name"), QStringLiteral("Worker")},
                             {QStringLiteral("membership_revision"), revision}};
    deliver(api, QStringLiteral("team-members"), {{QStringLiteral("members"), QJsonArray{worker}}});
    QTreeWidgetItem *row = nullptr;
    for (auto *tree : team.findChildren<QTreeWidget *>()) {
        const auto matches = tree->findItems(QStringLiteral("Worker"), Qt::MatchExactly);
        if (!matches.isEmpty()) { row = matches.first(); break; }
    }
    QVERIFY(row);
    row->treeWidget()->setCurrentItem(row);
    QTimer::singleShot(0, &team, [] {
        if (auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget())) { dialog->accept(); }
    });
    QVERIFY(QMetaObject::invokeMethod(&team, "manageMember"));
    QVERIFY(waitUntil([&] { return !writes.isEmpty(); }));
    QCOMPARE(writes.first().value(QStringLiteral("expected_revision")).toString(), revision);
    QVERIFY(waitUntil([&] { return refreshes > 0; }));
    QCOMPARE(writes.size(), 1);
    api.updateMember(QStringLiteral("worker"), {}, true);
    QVERIFY(waitUntil([&] { return writes.size() == 2; }));
    QVERIFY(!writes.last().contains(QStringLiteral("expected_revision")));
}

void EditorUiTests::olderMessagePages()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    int reads = 0;
    server.respond = [&](const QByteArray &request) {
        if (request.contains("/areas/beta/messages?")) {
            return WorkspaceServer::Response{QJsonDocument(messages(QStringLiteral("legacy"))).toJson()};
        }
        if (!request.contains("/areas/alpha/messages?")) { return WorkspaceServer::Response{}; }
        ++reads;
        const bool older = request.contains("cursor=page-1");
        const bool stale = request.contains("cursor=page-0");
        QJsonArray rows;
        for (int i = older ? 10 : 20; i <= (older ? 20 : 40); ++i) {
            rows.append(QJsonObject{{QStringLiteral("id"), QString::number(i)}, {QStringLiteral("body"), QString::number(i)}});
        }
        const QJsonObject page{{QStringLiteral("messages"), rows}, {QStringLiteral("has_more"), true},
                               {QStringLiteral("next_cursor"), older ? QStringLiteral("page-0") : QStringLiteral("page-1")}};
        return WorkspaceServer::Response{QJsonDocument(page).toJson(), QByteArray("200 OK"), stale ? 150 : 5};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.resize(1000, 640);
    team.show();
    team.setCapabilities(capabilities({QStringLiteral("areas.read"), QStringLiteral("messages.read")}));
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    auto *view = team.findChild<ChatView *>(QStringLiteral("messageList"));
    auto *older = team.findChild<QPushButton *>(QStringLiteral("olderMessages"));
    QVERIFY(older);
    QVERIFY(waitUntil([&] { return view->messageCount() == 21 && older->isEnabled(); }));
    view->verticalScrollBar()->setValue(0);
    older->click();
    QVERIFY(waitUntil([&] { return view->messageCount() == 31; }));
    QCOMPARE(view->messageAt(0).value(QStringLiteral("body")).toString(), QStringLiteral("10"));
    QVERIFY(waitUntil([&] { return view->verticalScrollBar()->value() > 0; }));
    older->click();
    QVERIFY(waitUntil([&] { return reads == 3; }));
    team.findChild<QListWidget *>(QStringLiteral("areaList"))->setCurrentRow(1);
    QVERIFY(waitUntil([&] { return view->messageCount() == 1; }));
    QTest::qWait(200);
    QVERIFY(older->isHidden());
    QCOMPARE(view->messageAt(0).value(QStringLiteral("body")).toString(), QStringLiteral("legacy"));
}

void EditorUiTests::messageSnapshotCannotOverwriteReturnedSpace_data()
{
    QTest::addColumn<bool>("oldFailure");
    QTest::newRow("old-snapshot") << false;
    QTest::newRow("old-error") << true;
}

void EditorUiTests::messageSnapshotCannotOverwriteReturnedSpace()
{
    QFETCH(bool, oldFailure);
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    int alphaReads = 0;
    server.respond = [&](const QByteArray &request) {
        if (request.startsWith("GET /__forge/editor/v1/areas/alpha/messages?")) {
            ++alphaReads;
            const auto body = QJsonDocument(messages(alphaReads == 1 ? QStringLiteral("Old snapshot") : QStringLiteral("Current snapshot"))).toJson(QJsonDocument::Compact);
            return WorkspaceServer::Response{body, oldFailure && alphaReads == 1 ? QByteArray("503 Service Unavailable") : QByteArray("200 OK"), alphaReads == 1 ? 250 : 10};
        }
        return WorkspaceServer::Response{};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("areas.read"), QStringLiteral("messages.read")}));
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    auto *areas = team.findChild<QListWidget *>(QStringLiteral("areaList"));
    auto *view = team.findChild<ChatView *>(QStringLiteral("messageList"));
    QSignalSpy status(&team, &TeamWorkspace::statusMessage);
    EditorPreferences preferences;
    preferences.safeGetRetries = 0;
    api.applyPreferences(preferences);
    QVERIFY(waitUntil([&] { return alphaReads == 1; }));
    areas->setCurrentRow(1);
    areas->setCurrentRow(0);
    QVERIFY(waitUntil([&] { return alphaReads == 2 && view->messageCount() == 1; }));
    QCOMPARE(view->messageAt(0).value(QStringLiteral("body")).toString(), QStringLiteral("Current snapshot"));
    QTest::qWait(300);
    QCOMPARE(view->messageAt(0).value(QStringLiteral("body")).toString(), QStringLiteral("Current snapshot"));
    QVERIFY(status.isEmpty());
}

void EditorUiTests::workspaceListSnapshotCannotOverwriteCurrent_data()
{
    QTest::addColumn<QString>("listKind");
    QTest::addColumn<bool>("oldFailure");
    for (const auto &kind : {QStringLiteral("attachments"), QStringLiteral("notes"), QStringLiteral("notes-refresh")}) {
        QTest::newRow(qPrintable(kind + QStringLiteral("-snapshot"))) << kind << false;
        QTest::newRow(qPrintable(kind + QStringLiteral("-error"))) << kind << true;
    }
}

void EditorUiTests::workspaceListSnapshotCannotOverwriteCurrent()
{
    QFETCH(QString, listKind);
    QFETCH(bool, oldFailure);
    const bool attachments = listKind == QStringLiteral("attachments");
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    int reads = 0;
    server.respond = [&](const QByteArray &request) {
        const bool target = attachments ? request.startsWith("GET /__forge/editor/v1/areas/alpha/attachments ")
            : request.startsWith("GET /__forge/editor/v1/notes?project=Alpha ");
        if (!target) { return WorkspaceServer::Response{}; }
        ++reads;
        const auto label = reads == 1 ? QStringLiteral("Old snapshot") : QStringLiteral("Current snapshot");
        const auto key = attachments ? QStringLiteral("attachments") : QStringLiteral("notes");
        const QJsonObject item{{attachments ? QStringLiteral("original_name") : QStringLiteral("title"), label}};
        return WorkspaceServer::Response{QJsonDocument(QJsonObject{{key, QJsonArray{item}}}).toJson(QJsonDocument::Compact),
            oldFailure && reads == 1 ? QByteArray("503 Service Unavailable") : QByteArray("200 OK"), reads == 1 ? 300 : 10};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    EditorPreferences preferences;
    preferences.safeGetRetries = 0;
    api.applyPreferences(preferences);
    TeamWorkspace team(&api);
    team.setProject(QStringLiteral("Alpha"));
    team.setCapabilities(capabilities({QStringLiteral("areas.read"), attachments ? QStringLiteral("attachments.read") : QStringLiteral("notes.read")}));
    if (attachments) { deliver(api, QStringLiteral("team-areas:Alpha"), spaces()); }
    else { team.refreshAll(); }
    QVERIFY(waitUntil([&] { return reads == 1; }));
    QSignalSpy status(&team, &TeamWorkspace::statusMessage);
    if (attachments) {
        auto *areas = team.findChild<QListWidget *>(QStringLiteral("areaList"));
        areas->setCurrentRow(1);
        areas->setCurrentRow(0);
    } else if (listKind == QStringLiteral("notes-refresh")) {
        team.refreshAll();
    } else {
        team.setProject(QStringLiteral("Beta"));
        team.setProject(QStringLiteral("Alpha"));
    }
    auto *tree = team.findChild<QTreeWidget *>(attachments ? QStringLiteral("attachmentList") : QStringLiteral("noteList"));
    QVERIFY(waitUntil([&] { return reads == 2 && tree->topLevelItemCount() == 1; }));
    QCOMPARE(tree->topLevelItem(0)->text(0), QStringLiteral("Current snapshot"));
    QTest::qWait(350);
    QCOMPARE(tree->topLevelItem(0)->text(0), QStringLiteral("Current snapshot"));
    QVERIFY(status.isEmpty());
}

void EditorUiTests::noteAcknowledgementPreservesNewerEdits()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    server.respond = [](const QByteArray &request) {
        return WorkspaceServer::Response{QByteArray("{}"), QByteArray("200 OK"), request.startsWith("POST ") ? 60 : 0};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("notes.write")}));
    auto *title = team.findChild<QLineEdit *>(QStringLiteral("noteTitle"));
    auto *body = team.findChild<QTextEdit *>(QStringLiteral("noteBody"));
    title->setText(QStringLiteral("First title"));
    body->setPlainText(QStringLiteral("Submitted body"));
    QVERIFY(QMetaObject::invokeMethod(&team, "saveNote"));
    title->setText(QStringLiteral("Newer title"));
    body->setPlainText(QStringLiteral("Newer body"));
    QTest::qWait(150);
    QCOMPARE(title->text(), QStringLiteral("Newer title"));
    QCOMPARE(body->toPlainText(), QStringLiteral("Newer body"));
}

void EditorUiTests::resetClearsSessionData()
{
    ApiClient api;
    TeamWorkspace team(&api);
    team.findChild<ChatComposer *>(QStringLiteral("messageComposer"))->setPlainText(QStringLiteral("private message"));
    team.findChild<QLineEdit *>(QStringLiteral("noteTitle"))->setText(QStringLiteral("private note"));
    team.findChild<QTextEdit *>(QStringLiteral("noteBody"))->setPlainText(QStringLiteral("private body"));
    auto *rows = team.findChild<QTableWidget *>(QStringLiteral("databaseRows"));
    rows->setRowCount(5);
    rows->setColumnCount(4);
    team.reset();
    QVERIFY(team.findChild<ChatComposer *>(QStringLiteral("messageComposer"))->toPlainText().isEmpty());
    QVERIFY(team.findChild<QLineEdit *>(QStringLiteral("noteTitle"))->text().isEmpty());
    QVERIFY(team.findChild<QTextEdit *>(QStringLiteral("noteBody"))->toPlainText().isEmpty());
    QCOMPARE(rows->rowCount(), 0);
    QCOMPARE(rows->columnCount(), 0);
}


void EditorUiTests::founderWildcardPermissions()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("*")}));
    team.refreshAll();
    QVERIFY(waitUntil([&] { return (server.requests.size()) == (6); }));
    QCOMPARE(server.requests.size(), 6);
    bool roles = false;
    bool audit = false;
    for (const auto &request : server.requests) {
        roles = roles || request.contains("/roles ");
        audit = audit || request.contains("/audit?");
    }
    QVERIFY(roles && audit);
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    QVERIFY(team.findChild<ChatComposer *>(QStringLiteral("messageComposer"))->isEnabled());
}

void EditorUiTests::restrictedNotesCarryReaderRank()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost, 0));
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("notes.write")}));
    team.findChild<QLineEdit *>(QStringLiteral("noteTitle"))->setText(QStringLiteral("Restricted note"));
    team.findChild<QComboBox *>(QStringLiteral("noteVisibility"))->setCurrentText(QStringLiteral("restricted"));
    auto *rank = team.findChild<QSpinBox *>(QStringLiteral("noteMinimumRank"));
    QCOMPARE(rank->value(), 100);
    rank->setValue(60);
    QVERIFY(QMetaObject::invokeMethod(&team, "saveNote"));
    QVERIFY(waitUntil([&] { return (server.requests.size()) == (1); }));
    QCOMPARE(server.requests.size(), 1);
    const auto request = server.requests.first();
    const auto body = QJsonDocument::fromJson(request.mid(request.indexOf("\r\n\r\n") + 4)).object();
    QCOMPARE(body.value(QStringLiteral("minimum_rank")).toInt(), 60);
    QCOMPARE(body.value(QStringLiteral("visibility")).toString(), QStringLiteral("restricted"));
}

void EditorUiTests::conversationKeepsSelectionAndEscapesContent()
{
    ChatView view;
    QVERIFY(view.setConversation({}, {}));
    QVERIFY(view.toPlainText().contains(QStringLiteral("beginning")));
    const QJsonArray records{QJsonObject{{QStringLiteral("body"), QStringLiteral("<img src='https://evil.test/pixel'>\nhello")},
                                        {QStringLiteral("display_name"), QStringLiteral("<Founder>")}}};
    QVERIFY(view.setConversation(records, {}));
    QVERIFY(view.toPlainText().contains(QStringLiteral("<Founder>")));
    QVERIFY(view.toPlainText().contains(QStringLiteral("<img src=")));
    auto cursor = view.textCursor();
    cursor.movePosition(QTextCursor::Start);
    cursor.movePosition(QTextCursor::Right, QTextCursor::KeepAnchor, 8);
    view.setTextCursor(cursor);
    const auto selected = view.textCursor().selectedText();
    QVERIFY(!view.setConversation(records, {}));
    QCOMPARE(view.textCursor().selectedText(), selected);
    QSignalSpy links(&view, &ChatView::attachmentRequested);
    view.anchorClicked(QUrl(QStringLiteral("forge-file:test-id")));
    QCOMPARE(links.size(), 1);
    QCOMPARE(links.first().first().toString(), QStringLiteral("test-id"));
    view.clearConversation();
    QVERIFY(view.setConversation({}, {}));
}

void EditorUiTests::conversationRefreshKeepsSelectedMessageAtBottom()
{
    ChatView view;
    view.resize(700, 500);
    view.show();
    QJsonArray records{QJsonObject{{QStringLiteral("body"), QStringLiteral("Copy this message")}}};
    QVERIFY(view.setConversation(records, {}));
    QVERIFY(waitUntil([&] { return view.verticalScrollBar()->value() == view.verticalScrollBar()->maximum(); }));
    auto cursor = view.document()->find(QStringLiteral("Copy this message"));
    QVERIFY(!cursor.isNull());
    view.setTextCursor(cursor);
    records.append(QJsonObject{{QStringLiteral("body"), QStringLiteral("New incoming message")}});
    QVERIFY(view.setConversation(records, {}));
    QCOMPARE(view.textCursor().selectedText(), QStringLiteral("Copy this message"));
    QVERIFY(waitUntil([&] { return view.verticalScrollBar()->value() == view.verticalScrollBar()->maximum(); }));
}

void EditorUiTests::composerSupportsMultilineAndFilePaste()
{
    ChatComposer composer;
    QSignalSpy send(&composer, &ChatComposer::sendRequested);
    QSignalSpy files(&composer, &ChatComposer::fileDropped);
    composer.setPlainText(QStringLiteral("first"));
    composer.moveCursor(QTextCursor::End);
    QTest::keyClick(&composer, Qt::Key_Return, Qt::ShiftModifier);
    QTest::keyClicks(&composer, QStringLiteral("second"));
    QCOMPARE(composer.toPlainText(), QStringLiteral("first\nsecond"));
    QCOMPARE(send.size(), 0);
    QTest::keyClick(&composer, Qt::Key_Return);
    QCOMPARE(send.size(), 1);
    composer.setPlainText(QString(8100, u'a'));
    QCOMPARE(composer.toPlainText().size(), 8000);
    QVERIFY(files.isEmpty());
}

void EditorUiTests::composerWrapsAndRejectsEmptySend()
{
    ChatComposer composer;
    composer.resize(230, 46);
    composer.show();
    QVERIFY(composer.placeholderText().size() < 40);
    QSignalSpy sent(&composer, &ChatComposer::sendRequested);
    composer.setPlainText(QStringLiteral("  "));
    QTest::keyClick(&composer, Qt::Key_Return);
    QVERIFY(sent.isEmpty());
    composer.setPlainText(QString(160, u'W'));
    QVERIFY(waitUntil([&] { return composer.height() > 46; }));
    QVERIFY(composer.height() <= 132);
    composer.clear();
    QVERIFY(waitUntil([&] { return composer.height() <= 50; }));
    composer.setPlainText(QString(7999, u'a') + QString::fromUtf8("😀") + QStringLiteral("tail"));
    QCOMPARE(composer.toPlainText().size(), 7999);
    QVERIFY(!composer.toPlainText().back().isHighSurrogate());
}

void EditorUiTests::oldCallClientExplainsRequiredUpdate()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    auto old = capabilities({QStringLiteral("*")});
    old.remove(QStringLiteral("call_client_revision"));
    team.setCapabilities(old);
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    auto *availability = team.findChild<QLabel *>(QStringLiteral("spaceAvailability"));
    QVERIFY(availability->text().contains(QStringLiteral("Update the main server")));
    auto *composer = team.findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    QVERIFY(composer->isEnabled());
    QVERIFY(composer->placeholderText().size() < 40);
    for (auto *button : team.findChildren<QPushButton *>()) {
        if (button->property("forgePermission") == QStringLiteral("messages.write")) {
            QVERIFY(!button->isEnabled());
            composer->setPlainText(QStringLiteral("Ready to send"));
            QVERIFY(button->isEnabled());
            composer->clear();
            QVERIFY(!button->isEnabled());
        }
        if (button->property("forgePermission") == QStringLiteral("calls.start")) {
            QVERIFY(!button->isEnabled());
            QVERIFY(button->toolTip().contains(QStringLiteral("Update")));
        }
    }
    team.setCapabilities(capabilities({QStringLiteral("*")}));
    QVERIFY(availability->text().isEmpty());
}

void EditorUiTests::staleCallFailureDoesNotCancelNewAreaCall_data()
{
    QTest::addColumn<bool>("ticketFailure");
    QTest::addColumn<bool>("returnToArea");
    QTest::newRow("old-start-new-area") << false << false;
    QTest::newRow("old-ticket-new-area") << true << false;
    QTest::newRow("old-start-returned-area") << false << true;
    QTest::newRow("old-ticket-returned-area") << true << true;
}

void EditorUiTests::staleCallFailureDoesNotCancelNewAreaCall()
{
    QFETCH(bool, ticketFailure);
    QFETCH(bool, returnToArea);
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    int starts = 0;
    int tickets = 0;
    int oldTickets = 0;
    server.respond = [&](const QByteArray &request) {
        if (request.startsWith("POST /__forge/editor/v1/calls ")) {
            ++starts;
            if (starts == 1) {
                return ticketFailure
                    ? WorkspaceServer::Response{QByteArray("{\"id\":\"alpha-call\"}"), QByteArray("201 Created"), 0}
                    : WorkspaceServer::Response{QByteArray("{\"detail\":\"Old area unavailable\"}"), QByteArray("503 Service Unavailable"), 150};
            }
            return WorkspaceServer::Response{QByteArray("{\"id\":\"beta-call\"}"), QByteArray("201 Created"), 350};
        }
        if (request.startsWith("POST /__forge/editor/v1/calls/alpha-call/ticket ")) {
            ++oldTickets;
            return WorkspaceServer::Response{QByteArray("{\"detail\":\"Old ticket unavailable\"}"), QByteArray("503 Service Unavailable"), 150};
        }
        if (request.startsWith("POST /__forge/editor/v1/calls/beta-call/ticket ")) { ++tickets; }
        return WorkspaceServer::Response{};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    TeamWorkspace team(&api);
    team.setCapabilities(capabilities({QStringLiteral("calls.start")}));
    deliver(api, QStringLiteral("team-areas:*"), spaces());
    auto *areas = team.findChild<QListWidget *>(QStringLiteral("areaList"));
    QSignalSpy failed(&api, &ApiClient::requestFailed);
    QSignalSpy status(&team, &TeamWorkspace::statusMessage);
    QVERIFY(QMetaObject::invokeMethod(&team, "startAudioCall"));
    QVERIFY(waitUntil([&] { return starts == 1; }));
    if (ticketFailure) { QVERIFY(waitUntil([&] { return oldTickets == 1; })); }
    areas->setCurrentRow(1);
    if (returnToArea) { areas->setCurrentRow(0); }
    QVERIFY(QMetaObject::invokeMethod(&team, "startAudioCall"));
    QVERIFY(waitUntil([&] { return starts == 2; }));
    QVERIFY(waitUntil([&] { return !failed.isEmpty(); }));
    QVERIFY(failed.first().at(0).toString().startsWith(ticketFailure ? QStringLiteral("team-call-ticket:alpha-call:")
                                                                 : QStringLiteral("team-call:alpha:")));
    QVERIFY(status.isEmpty());
    QVERIFY(waitUntil([&] { return tickets == 1; }));
}

void EditorUiTests::staleSessionResponseIsDiscarded_data()
{
    QTest::addColumn<QString>("responseKind");
    QTest::newRow("expired-profile") << QStringLiteral("unauthorized");
    QTest::newRow("old-profile") << QStringLiteral("profile");
    QTest::newRow("old-login") << QStringLiteral("login");
    QTest::newRow("old-download") << QStringLiteral("download");
    QTest::newRow("expired-download") << QStringLiteral("download-unauthorized");
}

void EditorUiTests::staleSessionResponseIsDiscarded()
{
    QFETCH(QString, responseKind);
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    server.respond = [&](const QByteArray &request) {
        if (request.contains("/auth/login ")) {
            return WorkspaceServer::Response{QByteArray("{\"access_token\":\"") + TestSession + QByteArray("\"}"), QByteArray("200 OK"), 120};
        }
        if (responseKind.endsWith(QStringLiteral("unauthorized"))) {
            return WorkspaceServer::Response{QByteArray("{\"detail\":\"Old session expired\"}"), QByteArray("401 Unauthorized"), 120};
        }
        return WorkspaceServer::Response{request.contains("/attachments/") ? QByteArray("old private file") : QByteArray("{\"display_name\":\"Old account\"}"), QByteArray("200 OK"), 120};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const auto target = directory.filePath(QStringLiteral("private.txt"));
    QSignalSpy received(&api, &ApiClient::jsonReceived);
    QSignalSpy failed(&api, &ApiClient::requestFailed);
    QSignalSpy downloaded(&api, &ApiClient::fileDownloaded);
    QSignalSpy activity(&api, &ApiClient::connectionActivityChanged);
    if (responseKind.startsWith(QStringLiteral("download"))) { api.downloadAttachment(QStringLiteral("old-file"), target, 1024); }
    else if (responseKind == QStringLiteral("login")) { api.login(QStringLiteral("old-account"), QStringLiteral("password")); }
    else { api.fetchProfile(); }
    QVERIFY(waitUntil([&] { return server.requests.size() == 1; }));
    auto replacement = TestSession;
    replacement[replacement.size() - 1] = 'z';
    QVERIFY(api.setSessionToken(replacement, &error));
    QVERIFY(waitUntil([&] { return !activity.isEmpty() && !activity.last().at(0).toBool(); }));
    QTest::qWait(100);
    QVERIFY(api.isConfigured());
    QVERIFY(received.isEmpty());
    QVERIFY(failed.isEmpty());
    QVERIFY(downloaded.isEmpty());
    QVERIFY(!QFile::exists(target));
    api.fetchProfile();
    QVERIFY(waitUntil([&] { return server.requests.size() == 2; }));
    QCOMPARE(requestHeader(server.requests.last(), QByteArray("Authorization")), QByteArray("Bearer ") + replacement);
}

void EditorUiTests::backgroundRefreshAndDownloadIntegrity()
{
    WorkspaceServer server;
    QVERIFY(server.listen(QHostAddress::LocalHost));
    server.respond = [](const QByteArray &request) {
        return WorkspaceServer::Response{request.startsWith("GET /__forge/editor/v1/attachments/")
            ? QByteArray("downloaded content") : QByteArray("{\"messages\":[],\"attachments\":[],\"calls\":[]}"), QByteArray("200 OK"), 20};
    };
    ApiClient api;
    QString error;
    QVERIFY(api.configure(server.url(), TestSession, true, &error));
    QSignalSpy activity(&api, &ApiClient::connectionActivityChanged);
    QSignalSpy received(&api, &ApiClient::jsonReceived);
    QSignalSpy failures(&api, &ApiClient::requestFailed);
    QSignalSpy downloaded(&api, &ApiClient::fileDownloaded);
    api.fetchMessages(QStringLiteral("alpha"));
    api.fetchAttachments(QStringLiteral("alpha"));
    api.fetchCalls(QStringLiteral("alpha"));
    QVERIFY(waitUntil([&] { return received.size() == 3; }));
    QVERIFY(activity.isEmpty());
    QTemporaryDir directory;
    const auto path = directory.filePath(QStringLiteral("existing.txt"));
    QFile file(path);
    QVERIFY(file.open(QIODevice::WriteOnly));
    file.write("keep original"); file.close();
    api.downloadAttachment(QStringLiteral("test"), path, 1024, QString(64, u'0'));
    QVERIFY(waitUntil([&] { return !failures.isEmpty(); }));
    QVERIFY(downloaded.isEmpty());
    QVERIFY(file.open(QIODevice::ReadOnly));
    QCOMPARE(file.readAll(), QByteArray("keep original")); file.close();
    failures.clear();
    api.downloadAttachment(QStringLiteral("test"), path, 1024,
        QString::fromLatin1(QCryptographicHash::hash(QByteArray("downloaded content"), QCryptographicHash::Sha256).toHex()));
    QVERIFY(waitUntil([&] { return downloaded.size() == 1; }));
    QVERIFY(file.open(QIODevice::ReadOnly));
    QCOMPARE(file.readAll(), QByteArray("downloaded content"));
    QVERIFY(failures.isEmpty());
}

void EditorUiTests::liveServerContract()
{
    const auto serverUrl = qEnvironmentVariable("FORGE_EDITOR_TEST_SERVER_URL");
    if (serverUrl.isEmpty()) { QSKIP("Run run_server_contract.py to test the canonical main-branch server."); }
    ApiClient api;
    QSignalSpy received(&api, &ApiClient::jsonReceived);
    QSignalSpy failures(&api, &ApiClient::requestFailed);
    QSignalSpy downloads(&api, &ApiClient::fileDownloaded);
    QJsonObject payload;
    const auto awaitPayload = [&received, &payload](const QString &operation) {
        QElapsedTimer deadline;
        deadline.start();
        while (deadline.elapsed() < 10'000) {
            for (qsizetype index = 0; index < received.size(); ++index) {
                if (received.at(index).at(0).toString() == operation) {
                    payload = received.takeAt(index).at(1).toJsonObject();
                    return true;
                }
            }
            QTest::qWait(10);
        }
        return false;
    };
    QString error;
    QVERIFY2(api.configureServer(QUrl(serverUrl), true, &error), qPrintable(error));
    api.setupFounder(QByteArray("forge-ui-test-setup-0123456789abcdefghijklmnopqrstuv"), QStringLiteral("ui.founder"),
                     QStringLiteral("Granite river orbits seven moons 42!"), QStringLiteral("UI Founder"));
    QVERIFY(awaitPayload(QStringLiteral("auth-setup")));
    QVERIFY(api.isConfigured());
    api.fetchCapabilities();
    QVERIFY(awaitPayload(QStringLiteral("capabilities")));
    const auto founderCapabilities = payload;
    QVERIFY(founderCapabilities.value(QStringLiteral("collaboration")).toBool());
    api.fetchProjects();
    QVERIFY(awaitPayload(QStringLiteral("projects")));
    QCOMPARE(payload.value(QStringLiteral("projects")).toArray().first().toObject().value(QStringLiteral("directory")).toString(), QStringLiteral("Workspace"));
    api.fetchDocuments(QStringLiteral("Workspace"));
    QVERIFY(awaitPayload(QStringLiteral("documents:Workspace")));
    QVERIFY(payload.value(QStringLiteral("documents")).toArray().size() >= 2);
    api.fetchDocument(QStringLiteral("Workspace"), QStringLiteral("config/40-resources.json"));
    QVERIFY(awaitPayload(QStringLiteral("document:Workspace:config/40-resources.json")));
    const auto sha = payload.value(QStringLiteral("sha256")).toString();
    api.saveDocument(QStringLiteral("Workspace"), QStringLiteral("config/40-resources.json"), QByteArray("{\"resources\":[]}\n"), sha);
    QVERIFY(awaitPayload(QStringLiteral("save:Workspace:config/40-resources.json")));
    api.validateProject(QStringLiteral("Workspace"));
    QVERIFY(awaitPayload(QStringLiteral("validate:Workspace")));
    api.updateProfile(QJsonObject{{QStringLiteral("status"), QStringLiteral("Online")}});
    QVERIFY(awaitPayload(QStringLiteral("team-profile-update")));
    QCOMPARE(payload.value(QStringLiteral("status")).toString(), QStringLiteral("Online"));
    api.createArea(QStringLiteral("Workspace"), QStringLiteral("Team chat"), QStringLiteral("Native server contract"), QStringLiteral("open"), 0);
    QVERIFY(awaitPayload(QStringLiteral("team-area-create:Workspace")));
    const auto area = payload.value(QStringLiteral("id")).toString();
    QVERIFY(!area.isEmpty());
    const auto body = QStringLiteral("Forge sohbet — merhaba 👋");
    api.postMessage(area, body);
    QVERIFY(awaitPayload(QStringLiteral("team-message:%1").arg(area)));
    api.fetchMessages(area);
    QVERIFY(awaitPayload(QStringLiteral("team-messages:%1").arg(area)));
    QCOMPARE(payload.value(QStringLiteral("messages")).toArray().last().toObject().value(QStringLiteral("body")).toString(), body);
    api.createNote(QStringLiteral("Workspace"), area, QStringLiteral("Contract note"), body, QStringLiteral("private"));
    QVERIFY(awaitPayload(QStringLiteral("team-note-create:Workspace")));
    api.fetchNotes(QStringLiteral("Workspace"));
    QVERIFY(awaitPayload(QStringLiteral("team-notes:Workspace")));
    QCOMPARE(payload.value(QStringLiteral("notes")).toArray().first().toObject().value(QStringLiteral("body")).toString(), body);
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const auto source = directory.filePath(QStringLiteral("Türkçe paylaşım 👋.txt"));
    QFile file(source);
    QVERIFY(file.open(QIODevice::WriteOnly));
    file.write(body.toUtf8());
    file.close();
    api.uploadAttachment(area, source, 1024 * 1024);
    QVERIFY(awaitPayload(QStringLiteral("team-attachment-upload:%1").arg(area)));
    const auto attachmentId = payload.value(QStringLiteral("id")).toString();
    QCOMPARE(payload.value(QStringLiteral("original_name")).toString(), QFileInfo(source).fileName());
    const auto attachmentSha = payload.value(QStringLiteral("sha256")).toString();
    api.fetchAttachments(area);
    QVERIFY(awaitPayload(QStringLiteral("team-attachments:%1").arg(area)));
    QCOMPARE(payload.value(QStringLiteral("attachments")).toArray().size(), 1);
    const auto target = directory.filePath(QStringLiteral("downloaded.txt"));
    api.downloadAttachment(attachmentId, target, 1024 * 1024, attachmentSha);
    QVERIFY(waitUntil([&] { return (downloads.size()) == (1); }));
    QCOMPARE(downloads.size(), 1);
    QFile downloaded(target);
    QVERIFY(downloaded.open(QIODevice::ReadOnly));
    QCOMPARE(downloaded.readAll(), body.toUtf8());
    api.fetchDatabases(QStringLiteral("Workspace"));
    QVERIFY(awaitPayload(QStringLiteral("team-databases:Workspace")));
    QCOMPARE(payload.value(QStringLiteral("databases")).toArray().first().toObject().value(QStringLiteral("alias")).toString(), QStringLiteral("primary"));
    api.fetchDatabaseRows(QStringLiteral("Workspace"), QStringLiteral("primary"), QStringLiteral("items"));
    QVERIFY(awaitPayload(QStringLiteral("team-rows:Workspace:primary:items")));
    const auto row = payload.value(QStringLiteral("rows")).toArray().first().toObject();
    QCOMPARE(row.value(QStringLiteral("name")).toString(), QStringLiteral("Native contract"));
    QVERIFY(!row.contains(QStringLiteral("secret")));
    api.startCall(area, QStringLiteral("audio"));
    QVERIFY(awaitPayload(QStringLiteral("team-call:%1").arg(area)));
    const auto call = payload.value(QStringLiteral("id")).toString();
    api.fetchCalls(area);
    QVERIFY(awaitPayload(QStringLiteral("team-calls:%1").arg(area)));
    QCOMPARE(payload.value(QStringLiteral("calls")).toArray().first().toObject().value(QStringLiteral("id")).toString(), call);
    api.createCallTicket(call);
    QVERIFY(awaitPayload(QStringLiteral("team-call-ticket:%1").arg(call)));
    QVERIFY(api.callClientUrl(payload.value(QStringLiteral("call_client_path")).toString(), payload.value(QStringLiteral("ticket")).toString()).isValid());
    api.fetchAudit(QStringLiteral("Workspace"));
    QVERIFY(awaitPayload(QStringLiteral("team-audit:Workspace")));
    QVERIFY(!payload.value(QStringLiteral("events")).toArray().isEmpty());
    api.createInvitation(QStringLiteral("00000000-0000-0000-0000-000000000003"), QStringLiteral("Workspace"), 1);
    QVERIFY(awaitPayload(QStringLiteral("team-invitation")));
    const auto invitation = payload.value(QStringLiteral("invitation")).toString();
    ApiClient worker;
    QSignalSpy workerReceived(&worker, &ApiClient::jsonReceived);
    QSignalSpy workerFailures(&worker, &ApiClient::requestFailed);
    QVERIFY(worker.configureServer(QUrl(serverUrl), true, &error));
    worker.registerMember(invitation, QStringLiteral("ui.worker"), QStringLiteral("Copper falcon maps quiet valleys 84!"), QStringLiteral("UI Worker"));
    QVERIFY(waitUntil([&] { return !workerReceived.isEmpty() || !workerFailures.isEmpty(); }));
    QVERIFY2(workerFailures.isEmpty(), workerFailures.isEmpty() ? "" : qPrintable(workerFailures.first().at(2).toString()));
    QVERIFY(worker.isConfigured());
    workerReceived.clear();
    worker.fetchCapabilities(QStringLiteral("Workspace"));
    QVERIFY(waitUntil([&] { return !workerReceived.isEmpty() || !workerFailures.isEmpty(); }));
    QVERIFY2(workerFailures.isEmpty(), workerFailures.isEmpty() ? "" : qPrintable(workerFailures.first().at(2).toString()));
    const auto workerCapabilities = workerReceived.first().at(1).toJsonObject();
    QVERIFY(!workerCapabilities.value(QStringLiteral("permissions")).toArray().contains(QStringLiteral("roles.read")));
    TeamWorkspace team(&worker);
    team.setProject(QStringLiteral("Workspace"));
    team.setCapabilities(workerCapabilities);
    team.refreshAll();
    auto *areas = team.findChild<QListWidget *>(QStringLiteral("areaList"));
    QVERIFY(waitUntil([&] { return areas->count() > 0; }));
    auto *composer = team.findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    QVERIFY(composer->isEnabled());
    composer->setPlainText(QStringLiteral("Worker reply"));
    QVERIFY(QMetaObject::invokeMethod(&team, "sendMessage"));
    QVERIFY(waitUntil([&] { return composer->toPlainText().isEmpty(); }));
    auto *messageList = team.findChild<ChatView *>(QStringLiteral("messageList"));
    QVERIFY(waitUntil([&] { return (messageList->messageCount()) == (2); }));
    QCOMPARE(messageList->messageCount(), 2);
    QCOMPARE(messageList->messageAt(1).value(QStringLiteral("body")).toString(), QStringLiteral("Worker reply"));
    QTest::qWait(100);
    QCOMPARE(workerFailures.size(), 0);
    QCOMPARE(failures.size(), 0);
    MainWindow window(nullptr, false);
    window.m_remoteMode = true;
    QVERIFY(window.m_api->configureServer(QUrl(serverUrl), true, &error));
    QSignalSpy windowFailures(window.m_api, &ApiClient::requestFailed);
    window.m_api->login(QStringLiteral("ui.worker"), QStringLiteral("Copper falcon maps quiet valleys 84!"));
    QVERIFY(waitUntil([&] { return (window.m_currentProject) == (QStringLiteral("Workspace")); }));
    QCOMPARE(window.m_currentProject, QStringLiteral("Workspace"));
    auto *windowAreas = window.m_teamWorkspace->findChild<QListWidget *>(QStringLiteral("areaList"));
    QVERIFY(waitUntil([&] { return windowAreas->count() > 0; }));
    QVERIFY(window.m_teamWorkspace->findChild<ChatComposer *>(QStringLiteral("messageComposer"))->isEnabled());
    QTest::qWait(100);
    QCOMPARE(windowFailures.size(), 0);
    const auto screenshot = qEnvironmentVariable("FORGE_EDITOR_TEST_SCREENSHOT");
    if (!screenshot.isEmpty()) {
        window.resize(1024, 640);
        window.show();
        QTest::qWait(300);
        QVERIFY(window.grab().save(screenshot));
        auto *header = window.m_disconnectButton->parentWidget();
        QVERIFY(header->rect().contains(window.m_disconnectButton->geometry()));
        QVERIFY(header->rect().contains(window.m_connectionLabel->geometry()));
        QVERIFY(!window.m_disconnectButton->geometry().intersects(window.m_connectionLabel->geometry()));
    }
    MainWindow founderWindow(nullptr, false);
    founderWindow.m_remoteMode = true;
    QVERIFY(founderWindow.m_api->configureServer(QUrl(serverUrl), true, &error));
    QSignalSpy founderWindowFailures(founderWindow.m_api, &ApiClient::requestFailed);
    founderWindow.m_api->login(QStringLiteral("ui.founder"), QStringLiteral("Granite river orbits seven moons 42!"));
    auto *founderComposer = founderWindow.m_teamWorkspace->findChild<ChatComposer *>(QStringLiteral("messageComposer"));
    QVERIFY(waitUntil([&] { return founderComposer->isEnabled(); }));
    QCOMPARE(founderWindow.m_currentProject, QStringLiteral("Workspace"));
    for (auto *button : founderWindow.m_teamWorkspace->findChildren<QPushButton *>()) {
        if (button->property("forgePermission") == QStringLiteral("calls.start")) { QVERIFY(button->isEnabled()); }
    }
    founderWindow.resize(1024, 640);
    founderWindow.show();
    QTest::qWait(60);
    auto *founderMessages = founderWindow.m_teamWorkspace->findChild<ChatView *>(QStringLiteral("messageList"));
    auto *founderAreas = founderWindow.m_teamWorkspace->findChild<QListWidget *>(QStringLiteral("areaList"));
    QVERIFY2(founderMessages->viewport()->height() >= 75, "Compact dock must show conversation rows, not just its header");
    QVERIFY2(founderAreas->viewport()->height() >= 35, "Compact dock must show the selected space");
    QVERIFY(founderWindow.rect().contains(QRect(founderComposer->mapTo(&founderWindow, QPoint(0, 0)), founderComposer->size())));
    founderComposer->setPlainText(QStringLiteral("Founder UI reply"));
    QTest::keyClick(founderComposer, Qt::Key_Return);
    QVERIFY(waitUntil([&] { return founderComposer->toPlainText().isEmpty(); }));
    QVERIFY(waitUntil([&] { return founderWindow.m_teamWorkspace->findChild<ChatView *>(QStringLiteral("messageList"))->messageCount() == 3; }));
    // Exercise the actual chat file drop -> background snapshot -> multipart -> server acknowledgement flow.
    founderMessages->fileDropped(source);
    QVERIFY(waitUntil([&] { return founderWindow.m_teamWorkspace->findChild<QLabel *>(QStringLiteral("transferStatus"))->text().contains(QStringLiteral("successfully")); }, 10000));
    QVERIFY(waitUntil([&] { return founderWindow.m_teamWorkspace->findChild<QTreeWidget *>(QStringLiteral("attachmentList"))->topLevelItemCount() == 2; }));
    QCOMPARE(founderWindowFailures.size(), 0);
    if (!screenshot.isEmpty()) { QVERIFY(founderWindow.grab().save(screenshot + QStringLiteral(".founder.png"))); }
    // Two sessions start from one real server revision and edit different lines.
    const auto project = QStringLiteral("Workspace");
    const auto document = QStringLiteral("app.json");
    const auto read = QStringLiteral("document:Workspace:app.json");
    const auto write = QStringLiteral("save:Workspace:app.json");
    api.fetchDocument(project, document);
    QVERIFY(awaitPayload(read));
    const auto initial = QJsonDocument::fromJson(payload.value(QStringLiteral("content")).toString().toUtf8()).object();
    const auto base = QJsonDocument(initial).toJson();
    api.saveDocument(project, document, base, payload.value(QStringLiteral("sha256")).toString());
    QVERIFY(awaitPayload(write));
    const auto baseSha = payload.value(QStringLiteral("sha256")).toString();
    founderWindow.m_pendingOpenOperation = read;
    founderWindow.m_pendingOpenGeneration = founderWindow.m_editGeneration;
    founderWindow.m_api->fetchDocument(project, document);
    QVERIFY(waitUntil([&] { return founderWindow.m_currentSha256 == baseSha; }));
    auto ours = initial;
    ours.insert(QStringLiteral("name"), QStringLiteral("Reviewed workspace"));
    founderWindow.m_codeEditor->setPlainText(QString::fromUtf8(QJsonDocument(ours).toJson()));
    auto theirs = initial;
    theirs.insert(QStringLiteral("version"), QStringLiteral("1.1.0"));
    const auto external = QJsonDocument(theirs).toJson();
    api.saveDocument(project, document, external, baseSha);
    QVERIFY(awaitPayload(write));
    const auto externalSha = payload.value(QStringLiteral("sha256")).toString();

    QTimer review;
    bool sawSaveCopy = false;
    bool applied = false;
    connect(&review, &QTimer::timeout, &founderWindow, [&] {
        auto *dialog = qobject_cast<QDialog *>(QApplication::activeModalWidget());
        if (!dialog) { return; }
        if (auto *merge = dialog->findChild<QPushButton *>(QStringLiteral("reviewMerge"))) {
            sawSaveCopy = dialog->findChild<QPushButton *>(QStringLiteral("saveConflictCopy")) != nullptr;
            merge->click();
        } else if (auto *apply = dialog->findChild<QPushButton *>(QStringLiteral("applyMerge")); apply && apply->isEnabled()) {
            applied = true;
            apply->click();
        } else { dialog->reject(); }
    });
    review.start(10);
    founderWindow.saveDocument();
    QVERIFY(waitUntil([&] { return founderWindow.m_pendingSaveDocument.isEmpty(); }));
    QVERIFY(sawSaveCopy && applied);
    QCOMPARE(founderWindowFailures.size(), 1);
    QCOMPARE(founderWindowFailures.first().at(1).toInt(), 409);
    QCOMPARE(founderWindow.m_currentSha256, externalSha);
    QCOMPARE(founderWindow.m_baseBytes, external);
    QVERIFY(founderWindow.m_dirty);
    ours.insert(QStringLiteral("version"), QStringLiteral("1.1.0"));
    QCOMPARE(QJsonDocument::fromJson(founderWindow.currentEditorBytes()).object(), ours);
    api.fetchDocument(project, document);
    QVERIFY(awaitPayload(read));
    QCOMPARE(payload.value(QStringLiteral("sha256")).toString(), externalSha);
    founderWindow.saveDocument();
    QVERIFY(waitUntil([&] { return !founderWindow.m_dirty; }));
    review.stop();
    api.fetchDocument(project, document);
    QVERIFY(awaitPayload(read));
    QCOMPARE(QJsonDocument::fromJson(payload.value(QStringLiteral("content")).toString().toUtf8()).object(), ours);
    QCOMPARE(founderWindowFailures.size(), 1);
    founderWindow.m_api->logout();
    window.m_api->logout();
    worker.logout();
    api.logout();
    QVERIFY(awaitPayload(QStringLiteral("auth-logout")));
}

QTEST_MAIN(EditorUiTests)
#include "tst_editor_ui.moc"
