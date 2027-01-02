#pragma once

#include <QByteArray>
#include <QDir>
#include <functional>
#include <QJsonObject>
#include <QString>

class DocumentCodec final {
public:
    static constexpr qint64 MaxLocalBytes = 16 * 1024 * 1024;
    static QString mergeDraft(const QString &base, const QString &local, const QString &incoming);
    static bool isLocalDirectory(const QString &path);
    static bool createLocalProject(const QString &workspace, const QString &name,
                                   const std::function<bool(const QDir &, QString &)> &writeFiles, QString &error);
    static bool readLocal(const QString &path, QByteArray &bytes, QString &error);
    static bool parseObject(const QByteArray &bytes, QJsonObject *object, QString *errorMessage);
    static QByteArray prettyJson(const QJsonObject &object);
    static QString sha256(const QByteArray &bytes);
    static bool isSafeDocumentPath(const QString &path, bool allowHooks);
    static bool saveRevision(const QString &path, const QByteArray &bytes, const QString &expected, QString &error);
    static bool saveAtomically(const QString &path, const QByteArray &bytes, QString *errorMessage);
};
