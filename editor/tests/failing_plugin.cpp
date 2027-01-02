#include <forgeeditor/IEditorPlugin.hpp>

#include <QCoreApplication>
#include <QVariant>

// Test-only module. Record whether the host actually reached native initialization.
class FailingPlugin final : public QObject, public ForgeEditor::IEditorPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID ForgeEditorPluginInterface_iid)
    Q_INTERFACES(ForgeEditor::IEditorPlugin)
public:
    QString pluginId() const override { return QStringLiteral("fixture.failure"); }
    QString displayName() const override { return QStringLiteral("Failing plugin"); }
    int apiVersion() const override { return ForgeEditor::PluginApiVersion; }
    bool initialize(ForgeEditor::EditorHost *, QString *error) override
    {
        QCoreApplication::instance()->setProperty("fixtureInitialized", true);
        *error = QStringLiteral("Expected initialization failure");
        return false;
    }
    void shutdown() override {}
};

#include "failing_plugin.moc"
