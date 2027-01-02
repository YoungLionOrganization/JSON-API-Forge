#include "DocumentCodec.hpp"

#include <QCoreApplication>
#include <QCryptographicHash>
#include <QFile>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonParseError>
#include <QLockFile>
#include <QRegularExpression>
#include <QSaveFile>
#include <QSet>
#include <QTemporaryDir>

namespace {
// Qt has already checked the syntax. Inspect the source before handing its
// map to an editor, since the map retains only one value per decoded key.
qsizetype duplicateMemberOffset(const QByteArray &bytes)
{
    QList<QSet<QString>> objects;
    for (qsizetype i = 0; i < bytes.size(); ++i) {
        if (bytes.at(i) == '{') {
            objects.emplaceBack();
        } else if (bytes.at(i) == '}') {
            objects.removeLast();
        } else if (bytes.at(i) == '"') {
            const auto start = i;
            bool needsDecoding = false;
            while (++i < bytes.size() && bytes.at(i) != '"') {
                if (bytes.at(i) == '\\') {
                    needsDecoding = true;
                    ++i;
                } else if (static_cast<unsigned char>(bytes.at(i)) >= 0x80) {
                    needsDecoding = true;
                }
            }
            auto next = i + 1;
            while (next < bytes.size() && QByteArrayView(" \t\r\n").contains(bytes.at(next))) {
                ++next;
            }
            if (next >= bytes.size() || bytes.at(next) != ':') {
                continue;
            }

            const auto token = QByteArrayView(bytes).sliced(start, i - start + 1);
            QString name;
            if (needsDecoding) {
                // Let Qt interpret escapes and surrogate pairs exactly as in the document.
                const auto key = QJsonDocument::fromJson(QByteArray("[") + token.toByteArray() + "]");
                name = key.array().first().toString();
            } else {
                name = QString::fromLatin1(token.sliced(1, token.size() - 2));
            }
            auto &members = objects.last();
            if (members.contains(name)) {
                return start;
            }
            members.insert(name);
        }
    }
    return -1;
}
} // namespace

QString DocumentCodec::mergeDraft(const QString &base, const QString &local, const QString &incoming)
{
    if (base == local) { return incoming; }
    if (base == incoming || local == incoming) { return local; }

    // Treat each side as one changed span. Ambiguous alignments stay visible for manual review.
    const auto lines = base.split(u'\n');
    struct Edit {
        qsizetype start;
        qsizetype end;
        QStringList replacement;
    };
    const auto edit = [&lines](const QString &text) {
        const auto other = text.split(u'\n');
        const auto common = qMin(lines.size(), other.size());
        qsizetype start = 0;
        while (start < common && lines.at(start) == other.at(start)) { ++start; }
        qsizetype suffix = 0;
        while (suffix < common - start && lines.at(lines.size() - suffix - 1) == other.at(other.size() - suffix - 1)) {
            ++suffix;
        }
        return Edit{start, lines.size() - suffix, other.mid(start, other.size() - start - suffix)};
    };
    const auto left = edit(local);
    const auto right = edit(incoming);
    const auto &first = left.start < right.start ? left : right;
    const auto &last = left.start < right.start ? right : left;
    auto draft = lines.mid(0, first.start);
    if (first.start != last.start && first.end <= last.start) {
        draft << first.replacement << lines.mid(first.end, last.start - first.end) << last.replacement << lines.mid(last.end);
    } else {
        const auto end = qMax(left.end, right.end);
        const auto variant = [&](const Edit &change) {
            return lines.mid(first.start, change.start - first.start)
                   + change.replacement + lines.mid(change.end, end - change.end);
        };
        draft << QStringLiteral("<<<<<<< LOCAL") << variant(left) << QStringLiteral("=======")
              << variant(right) << QStringLiteral(">>>>>>> INCOMING") << lines.mid(end);
    }
    return draft.join(u'\n');
}

bool DocumentCodec::isLocalDirectory(const QString &path)
{
    const QFileInfo info(path);
    return !path.isEmpty() && !info.isSymLink() && !info.isJunction() && info.isDir();
}

bool DocumentCodec::readLocal(const QString &path, QByteArray &bytes, QString &error)
{
    const QFileInfo info(path);
    if (!isLocalDirectory(info.absolutePath()) || info.isSymLink() || !info.isFile()) {
        error = QStringLiteral("Select a regular document file without a symbolic link.");
        return false;
    }
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) {
        error = file.errorString();
        return false;
    }
    const auto size = file.size();
    if (size < 0) {
        error = QStringLiteral("Cannot determine the document size.");
        return false;
    }
    if (size > MaxLocalBytes) {
        error = QStringLiteral("Local documents are limited to 16 MiB.");
        return false;
    }
    auto data = file.read(size + 1);
    if (file.error() != QFileDevice::NoError) {
        error = file.errorString();
        return false;
    }
    if (data.size() != size || file.size() != size) {
        error = QStringLiteral("The document changed while reading. Try opening it again.");
        return false;
    }
    if (!data.isValidUtf8() || data.startsWith("\xef\xbb\xbf")) {
        error = QStringLiteral("Convert a copy to UTF-8 without a byte order mark before editing.");
        return false;
    }
    bytes.swap(data);
    return true;
}

bool DocumentCodec::parseObject(const QByteArray &bytes, QJsonObject *object, QString *errorMessage)
{
    QJsonParseError error;
    const auto document = QJsonDocument::fromJson(bytes, &error);
    if (error.error != QJsonParseError::NoError) {
        if (errorMessage != nullptr) {
            *errorMessage = QStringLiteral("%1 at byte %2").arg(error.errorString()).arg(error.offset);
        }
        return false;
    }
    if (!document.isObject()) {
        if (errorMessage != nullptr) {
            *errorMessage = QStringLiteral("The JSON document root must be an object.");
        }
        return false;
    }
    if (const auto offset = duplicateMemberOffset(bytes); offset >= 0) {
        if (errorMessage != nullptr) {
            *errorMessage = QStringLiteral("Duplicate JSON member at byte %1").arg(offset);
        }
        return false;
    }
    if (object != nullptr) {
        *object = document.object();
    }
    return true;
}

QByteArray DocumentCodec::prettyJson(const QJsonObject &object)
{
    return QJsonDocument(object).toJson(QJsonDocument::Indented);
}

QString DocumentCodec::sha256(const QByteArray &bytes)
{
    return QString::fromLatin1(QCryptographicHash::hash(bytes, QCryptographicHash::Sha256).toHex());
}

bool DocumentCodec::isSafeDocumentPath(const QString &path, bool allowHooks)
{
    if (path.isEmpty() || path.startsWith(u'/') || path.contains(u'\\') || path.contains(u'%')
        || path.contains(QChar::Null) || path.contains(u'\r') || path.contains(u'\n')) {
        return false;
    }
    const auto parts = path.split(u'/', Qt::KeepEmptyParts);
    if (parts.contains(QString()) || parts.contains(QStringLiteral(".")) || parts.contains(QStringLiteral(".."))) {
        return false;
    }
    if (path == QStringLiteral("app.json")) {
        return true;
    }
    if (parts.size() != 2) {
        return false;
    }
    static const QRegularExpression JsonNamePattern(
        QStringLiteral(R"(^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,126}[A-Za-z0-9])?\.json$)"));
    static const QRegularExpression HookNamePattern(
        QStringLiteral(R"(^[A-Za-z0-9](?:[A-Za-z0-9._-]{0,126}[A-Za-z0-9])?\.py$)"));
    if (parts.at(0) == QStringLiteral("config")) {
        return JsonNamePattern.match(parts.at(1)).hasMatch();
    }
    if (parts.at(0) == QStringLiteral("graphs")) {
        static const QRegularExpression GraphNamePattern(QStringLiteral(R"(^[a-z0-9](?:[a-z0-9._-]{0,94}[a-z0-9])?\.forgegraph\.json$)"));
        return GraphNamePattern.match(parts.at(1)).hasMatch();
    }
    return allowHooks && parts.at(0) == QStringLiteral("hooks")
        && HookNamePattern.match(parts.at(1)).hasMatch();
}

namespace {
bool writeDocument(const QString &path, const QByteArray &bytes, const QString *expected, QString &error)
{
    QSaveFile file(path);
    file.setDirectWriteFallback(false);
    if (!file.open(QIODevice::WriteOnly) || file.write(bytes) != bytes.size()) {
        error = file.errorString();
        return false;
    }
    // Check after staging to keep the interval before replacement short.
    if (expected != nullptr) {
        const QFileInfo target(path);
        if (!DocumentCodec::isLocalDirectory(target.absolutePath()) || target.isSymLink()) {
            error = QStringLiteral("The document or its directory changed or is linked.");
            return false;
        }
        if (*expected == QStringLiteral("new")) {
            if (target.exists()) {
                error = QStringLiteral("A file already exists at this location.");
                return false;
            }
        } else {
            if (!target.exists()) {
                error = QStringLiteral("The document was moved or deleted.");
                return false;
            }
            QByteArray current;
            if (!DocumentCodec::readLocal(path, current, error)) {
                return false;
            }
            if (DocumentCodec::sha256(current) != *expected) {
                error = QStringLiteral("The document changed on disk since you opened it.");
                return false;
            }
        }
    }
    if (!file.commit()) {
        error = file.errorString();
        return false;
    }
    return true;
}
} // namespace

bool DocumentCodec::saveRevision(const QString &path, const QByteArray &bytes, const QString &expected, QString &error)
{
    const QFileInfo target(path);
    if (expected.isEmpty() || !isLocalDirectory(target.absolutePath()) || target.isSymLink()) {
        error = QStringLiteral("Cannot verify the original document at this location.");
        return false;
    }
    QLockFile lock(path + QStringLiteral(".forge.lock"));
    if (!lock.tryLock(0)) {
        error = QStringLiteral("Cannot lock this document for saving. Check permissions or retry after other saves finish.");
        return false;
    }
    return writeDocument(path, bytes, &expected, error);
}

bool DocumentCodec::saveAtomically(const QString &path, const QByteArray &bytes, QString *errorMessage)
{
    QString error;
    const bool saved = writeDocument(path, bytes, nullptr, error);
    if (!saved && errorMessage != nullptr) {
        *errorMessage = error;
    }
    return saved;
}

bool DocumentCodec::createLocalProject(const QString &workspace, const QString &name,
                                       const std::function<bool(const QDir &, QString &)> &writeFiles, QString &error)
{
    if (!isLocalDirectory(workspace) || name.isEmpty() || name.contains(u'/') || name.contains(u'\\')
        || name.contains(u':') || name.contains(QChar::Null) || name == QStringLiteral(".") || name == QStringLiteral("..")) {
        error = QCoreApplication::translate("DocumentCodec", "Choose a local workspace and a safe directory name.");
        return false;
    }
    const auto canonical = QFileInfo(workspace).canonicalFilePath();
    if (canonical.isEmpty()) {
        error = QCoreApplication::translate("DocumentCodec", "Could not resolve the workspace directory.");
        return false;
    }
    const QDir root(canonical);
    const QFileInfo target(root.filePath(name));
    if (target.exists() || target.isSymLink()) {
        error = QCoreApplication::translate("DocumentCodec", "The project target already exists or is unavailable.");
        return false;
    }
    QTemporaryDir staging(root.filePath(QStringLiteral(".forge-project-XXXXXX")));
    if (!staging.isValid()) {
        error = staging.errorString();
        return false;
    }
    const QDir stage(staging.path());
    if (!stage.mkdir(QStringLiteral("config")) || !stage.mkdir(QStringLiteral("hooks"))) {
        error = QCoreApplication::translate("DocumentCodec", "Could not create the project directory structure.");
        return false;
    }
    if (!writeFiles(stage, error)) {
        return false;
    }
    if (!QDir().rename(staging.path(), target.filePath())) {
        error = QCoreApplication::translate("DocumentCodec", "Could not publish the project. Check permissions and the target name.");
        return false;
    }
    staging.setAutoRemove(false);
    return true;
}
