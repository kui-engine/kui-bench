// 确定性数据（spec/SPEC.md §4，与 harness/benchdata.py、impl/kui/main.cpp 逐字节相同）。纯标准 C++，不依赖 Qt。
#pragma once

#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

namespace bench {

struct XorShift32 {
    uint32_t s;
    uint32_t next() {
        uint32_t x = s;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        s = x;
        return x;
    }
};

inline const char* const SYL[] = {"ka", "lo", "mi", "nu", "ra", "se", "ti", "vo", "ze", "pa", "qu", "do", "fe", "gi", "ha", "jo"};
inline const char* const STATUS[] = {"运行中", "已暂停", "异常", "已完成"};
inline const char* const REGION[] = {"cn-north-1", "cn-east-2", "cn-south-1", "ap-southeast-1", "eu-west-1", "us-east-1"};
inline const char* const LEVEL[] = {"INFO", "INFO", "INFO", "INFO", "DEBUG", "DEBUG", "WARN", "ERROR"};
inline const char* const SRC[] = {"gateway", "scheduler", "storage", "auth", "billing", "worker"};
inline const char* const VERB[] = {"接收", "完成", "重试", "转发", "丢弃", "缓存"};

struct Row {
    std::string id, name, region, time;
    int status = 0;
    uint32_t cents = 0;
};

inline std::string money(uint32_t c) {
    char b[32];
    std::snprintf(b, sizeof b, "%u.%02u", c / 100, c % 100);
    return b;
}

inline std::string clock2(uint32_t t) {
    char b[16];
    std::snprintf(b, sizeof b, "%02u:%02u:%02u", t / 3600, t / 60 % 60, t % 60);
    return b;
}

// §5.3：第 seq 次更新里第 i 行的新数值（分）
inline uint32_t updateCents(uint32_t i, uint32_t seq) {
    return static_cast<uint32_t>((static_cast<uint64_t>(i) * 7919 + static_cast<uint64_t>(seq) * 104729) % 10000000);
}

inline std::vector<Row> tableRows(int n) {
    XorShift32 rng{0x12345678u};
    std::vector<Row> rows(static_cast<size_t>(n));
    for (int i = 0; i < n; ++i) {
        uint32_t r[7];
        for (auto& v : r) v = rng.next();
        Row& row = rows[static_cast<size_t>(i)];
        row.id = std::to_string(i + 1);
        row.name = std::string(SYL[r[0] % 16]) + SYL[r[1] % 16] + "-" + std::to_string(100 + r[2] % 900);
        row.status = static_cast<int>(r[3] % 4);
        row.region = REGION[r[4] % 6];
        row.cents = r[5] % 10000000;
        row.time = clock2(r[6] % 86400);
    }
    return rows;
}

// §4.2 的导出格式
inline std::string tsv(const std::vector<Row>& rows) {
    std::string out;
    out.reserve(rows.size() * 64);
    for (const Row& r : rows) {
        out += r.id; out += '\t'; out += r.name; out += '\t'; out += STATUS[r.status]; out += '\t';
        out += r.region; out += '\t'; out += money(r.cents); out += '\t'; out += r.time; out += '\n';
    }
    return out;
}

struct LogRow {
    std::string time, level, message;
};

// §4.4：第 k 行（k 从 0 起）
struct LogGen {
    XorShift32 rng{0x9E3779B9u};
    uint32_t k = 0;
    LogRow next() {
        uint32_t r[5];
        for (auto& v : r) v = rng.next();
        uint32_t ms = k * 50;
        char t[24];
        std::snprintf(t, sizeof t, "%s.%03u", clock2(ms / 1000).c_str(), ms % 1000);
        LogRow row;
        row.time = t;
        row.level = LEVEL[r[0] % 8];
        row.message = std::string(SRC[r[1] % 6]) + " " + VERB[r[2] % 6] + " 请求 #" + std::to_string(100000 + r[3] % 900000) +
                      " 用时 " + std::to_string(r[4] % 1000) + " ms";
        ++k;
        return row;
    }
};

}  // namespace bench
