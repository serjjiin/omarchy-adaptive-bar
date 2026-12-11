function memory(text) {
    var fields = {};
    String(text).split("\n").forEach(function(line) {
        var match = /^(MemTotal|MemAvailable):\s+(\d+)\s+kB/.exec(line);
        if (match) fields[match[1]] = Number(match[2]);
    });
    if (!(fields.MemTotal > 0) || fields.MemAvailable === undefined
            || fields.MemAvailable > fields.MemTotal) return null;
    var used = fields.MemTotal - fields.MemAvailable;
    return {usedGiB: used / 1048576, totalGiB: fields.MemTotal / 1048576,
        availableGiB: fields.MemAvailable / 1048576, percent: used * 100 / fields.MemTotal};
}

function cpu(text) {
    var match = /^cpu\s+(.+)$/m.exec(String(text));
    if (!match) return null;
    var fields = match[1].trim().split(/\s+/).map(Number);
    if (fields.length < 4 || fields.some(function(n) { return !isFinite(n) || n < 0; })) return null;
    // guest and guest_nice are already included in user and nice.
    var total = fields.slice(0, 8).reduce(function(sum, n) { return sum + n; }, 0);
    return {total: total, idle: fields[3] + (fields[4] || 0)};
}

function cpuPercent(previous, current) {
    if (!previous || !current) return null;
    var total = current.total - previous.total;
    var idle = current.idle - previous.idle;
    if (total <= 0 || idle < 0 || idle > total) return null;
    return Math.max(0, Math.min(100, (total - idle) * 100 / total));
}

function temperature(text) {
    var value = Number(String(text).trim()) / 1000;
    return String(text).trim() !== "" && isFinite(value) && value >= -20 && value <= 130 ? value : null;
}
