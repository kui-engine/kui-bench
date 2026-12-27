// 测量契约在 Qt 一侧的对象：C++ 模型（QAbstractListModel）与单例 Bench，经 QML_ELEMENT / QML_SINGLETON 注册进 QML 模块 BenchApp。
// 官方推荐的做法：数据留在 C++，QML 通过模型的角色（roles）绑定；改数据后发 dataChanged，绑定自动刷新。
#pragma once

#include <QAbstractListModel>
#include <QObject>
#include <QString>
#include <QJSEngine>
#include <QQmlEngine>
#include <QtQml/qqmlregistration.h>

#include <deque>
#include <vector>

#include "data.h"

namespace bench {

// 仪表盘表格：10 000 行（或 --rows N），行数据在 std::vector<Row>，dump 与界面读的是同一份。
class TableModel : public QAbstractListModel {
    Q_OBJECT
    QML_ELEMENT
    QML_UNCREATABLE("由 Bench 单例提供")
public:
    enum Roles { IdRole = Qt::UserRole + 1, NameRole, StatusRole, RegionRole, ValueRole, TimeRole };

    explicit TableModel(int rows, QObject* parent = nullptr) : QAbstractListModel(parent), rows_(tableRows(rows)) {}

    int rowCount(const QModelIndex& parent = QModelIndex()) const override { return parent.isValid() ? 0 : static_cast<int>(rows_.size()); }

    QVariant data(const QModelIndex& index, int role) const override {
        if (!index.isValid() || index.row() < 0 || index.row() >= static_cast<int>(rows_.size())) return {};
        const Row& r = rows_[static_cast<size_t>(index.row())];
        switch (role) {
            case IdRole: return QString::fromStdString(r.id);
            case NameRole: return QString::fromStdString(r.name);
            case StatusRole: return QString::fromUtf8(STATUS[r.status]);
            case RegionRole: return QString::fromStdString(r.region);
            case ValueRole: return QString::fromStdString(money(r.cents));
            case TimeRole: return QString::fromStdString(r.time);
            default: return {};
        }
    }

    QHash<int, QByteArray> roleNames() const override {
        return {{IdRole, "idText"}, {NameRole, "name"}, {StatusRole, "status"}, {RegionRole, "region"}, {ValueRole, "value"}, {TimeRole, "time"}};
    }

    const std::vector<Row>& rows() const { return rows_; }

    // §5.3：前 1000 行（或全部，不足 1000）的数值改成第 seq 次更新的值，发一次 dataChanged（只带 ValueRole）
    void applyUpdate(uint32_t seq) {
        size_t m = std::min<size_t>(1000, rows_.size());
        if (m == 0) return;
        for (size_t i = 0; i < m; ++i) rows_[i].cents = updateCents(static_cast<uint32_t>(i), seq);
        emit dataChanged(index(0), index(static_cast<int>(m) - 1), {ValueRole});
    }

    // 对照路径：同样的数据，但每改一格就发一次 dataChanged（相当于逐格 setData）
    void applyUpdateCells(uint32_t seq) {
        size_t m = std::min<size_t>(1000, rows_.size());
        for (size_t i = 0; i < m; ++i) {
            rows_[i].cents = updateCents(static_cast<uint32_t>(i), seq);
            const QModelIndex ix = index(static_cast<int>(i));
            emit dataChanged(ix, ix, {ValueRole});
        }
    }

private:
    std::vector<Row> rows_;
};

// 日志：最多 --log-max 行；追加时在末尾插入一行，超出上限就删最早的一行。
class LogModel : public QAbstractListModel {
    Q_OBJECT
    QML_ELEMENT
    QML_UNCREATABLE("由 Bench 单例提供")
public:
    enum Roles { TimeRole = Qt::UserRole + 1, LevelRole, MessageRole };

    explicit LogModel(int maxRows, QObject* parent = nullptr) : QAbstractListModel(parent), max_(maxRows) {}

    int rowCount(const QModelIndex& parent = QModelIndex()) const override { return parent.isValid() ? 0 : static_cast<int>(rows_.size()); }

    QVariant data(const QModelIndex& index, int role) const override {
        if (!index.isValid() || index.row() < 0 || index.row() >= static_cast<int>(rows_.size())) return {};
        const LogRow& r = rows_[static_cast<size_t>(index.row())];
        switch (role) {
            case TimeRole: return QString::fromStdString(r.time);
            case LevelRole: return QString::fromStdString(r.level);
            case MessageRole: return QString::fromStdString(r.message);
            default: return {};
        }
    }

    QHash<int, QByteArray> roleNames() const override { return {{TimeRole, "time"}, {LevelRole, "level"}, {MessageRole, "message"}}; }

    uint32_t generated() const { return gen_.k; }

    // 启动时预载（QML 还没绑定模型，直接填，不发信号）
    void preload(int n) {
        for (int i = 0; i < n; ++i) rows_.push_back(gen_.next());
        while (static_cast<int>(rows_.size()) > max_) rows_.pop_front();
    }

    void append() {
        beginInsertRows(QModelIndex(), static_cast<int>(rows_.size()), static_cast<int>(rows_.size()));
        rows_.push_back(gen_.next());
        endInsertRows();
        if (static_cast<int>(rows_.size()) > max_) {
            beginRemoveRows(QModelIndex(), 0, 0);
            rows_.pop_front();
            endRemoveRows();
        }
    }

private:
    int max_;
    LogGen gen_;
    std::deque<LogRow> rows_;
};

struct Options {
    QString screen = "dashboard";
    QString theme = "light";
    int rows = 10000;
    int logPreload = 0;
    int logInterval = 50;
    int logMax = 1000;
    QString dumpData;
    QString tableMode = "virtual";   // virtual = ListView（主实现）；full = Flickable + Column + Repeater（整表对照）
    QString skin = "default";        // default = 平台默认样式的官方控件（主实现）；design = Basic 样式 + 自定义控件（对照）
    int probeLayout = 0;
    QString updatePath = "batch";    // batch = 前 1000 行改完发一次 dataChanged（主实现）；cell = 逐格一次 dataChanged（对照，不同口径）
};

// 单例：QML 里的 `Bench`。属性都是只读的启动参数与由模型算出的统计卡文字，另有可变的更新标记。
class Bench : public QObject {
    Q_OBJECT
    QML_ELEMENT
    QML_SINGLETON
    Q_PROPERTY(QString screen READ screen CONSTANT)
    Q_PROPERTY(bool dark READ dark CONSTANT)
    Q_PROPERTY(bool fullTable READ fullTable CONSTANT)
    Q_PROPERTY(bool designSkin READ designSkin CONSTANT)
    Q_PROPERTY(bool updateOdd READ updateOdd NOTIFY updateOddChanged)
    Q_PROPERTY(TableModel* table READ table CONSTANT)
    Q_PROPERTY(LogModel* log READ log CONSTANT)
    Q_PROPERTY(QString cardRunning READ cardRunning CONSTANT)
    Q_PROPERTY(QString cardFailed READ cardFailed CONSTANT)
    Q_PROPERTY(QString cardAverage READ cardAverage CONSTANT)
    Q_PROPERTY(QString cardMaximum READ cardMaximum CONSTANT)
    Q_PROPERTY(QString logCount READ logCount NOTIFY logAppended)
public:
    explicit Bench(const Options& o, QObject* parent = nullptr)
        : QObject(parent), opt_(o), table_(new TableModel(o.screen == "dashboard" ? o.rows : 0, this)), log_(new LogModel(o.logMax, this)) {
        uint64_t total = 0;
        uint32_t running = 0, failed = 0, maxCents = 0;
        for (const Row& r : table_->rows()) {
            if (r.status == 0) ++running;
            if (r.status == 2) ++failed;
            total += r.cents;
            if (r.cents > maxCents) maxCents = r.cents;
        }
        const auto n = table_->rows().size();
        running_ = QString::number(running);
        failed_ = QString::number(failed);
        average_ = n ? QString::fromStdString(money(static_cast<uint32_t>(total / n))) : QStringLiteral("0.00");
        maximum_ = QString::fromStdString(money(maxCents));
        if (o.screen == "log") log_->preload(o.logPreload);
    }

    static Bench*& instance() { static Bench* p = nullptr; return p; }
    // QML_SINGLETON 的工厂：返回 main() 里建好的那个对象，所有权留在 C++ 一侧
    static Bench* create(QQmlEngine*, QJSEngine*) {
        QJSEngine::setObjectOwnership(instance(), QJSEngine::CppOwnership);
        return instance();
    }

    QString screen() const { return opt_.screen; }
    bool dark() const { return opt_.theme == "dark"; }
    bool fullTable() const { return opt_.tableMode == "full"; }
    bool designSkin() const { return opt_.skin == "design"; }
    bool updateOdd() const { return odd_; }
    TableModel* table() const { return table_; }
    LogModel* log() const { return log_; }
    QString cardRunning() const { return running_; }
    QString cardFailed() const { return failed_; }
    QString cardAverage() const { return average_; }
    QString cardMaximum() const { return maximum_; }
    QString logCount() const { return QString::number(log_->generated()) + QStringLiteral(" 行"); }
    const Options& options() const { return opt_; }

    // 在 GUI 线程里执行：改前 1000 行的数据（dataChanged）并翻转更新标记；绑定在同一次事件处理里重新求值
    void applyUpdate(uint32_t seq) {
        if (opt_.updatePath == "cell") table_->applyUpdateCells(seq);
        else table_->applyUpdate(seq);
        odd_ = (seq % 2) != 0;
        emit updateOddChanged();
    }

    void appendLog() {
        log_->append();
        emit logAppended();
    }

signals:
    void updateOddChanged();
    void logAppended();

private:
    Options opt_;
    TableModel* table_;
    LogModel* log_;
    QString running_, failed_, average_, maximum_;
    bool odd_ = false;
};

}  // namespace bench
