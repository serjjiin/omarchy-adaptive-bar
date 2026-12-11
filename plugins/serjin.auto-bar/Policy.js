// No window titles or other user text are exposed by this policy.
function classify(monitor, screen, windows) {
    if (!monitor || !screen || !monitor.activeWorkspace)
        return {kind: "pending", visible: false, count: 0, floating: false};
    var ws = monitor.activeWorkspace.id;
    var mi = monitor.lastIpcObject || {};
    var special = mi.specialWorkspace ? mi.specialWorkspace.id : 0;
    var relevant = [];
    for (var i = 0; i < windows.length; i++) {
        var w = windows[i];
        var ipc = w.lastIpcObject || {};
        if (ipc.hidden || ipc.mapped === false) continue;
        var wid = w.workspace ? w.workspace.id : (ipc.workspace ? ipc.workspace.id : 0);
        if (ipc.monitor !== undefined && ipc.monitor !== monitor.id) continue;
        if (wid === ws || (special && wid === special) || ipc.pinned) relevant.push(ipc);
    }
    var floats = false;
    var fullscreen = false;
    var covered = false;
    var tiled = 0;
    var width = screen.width;
    var height = screen.height;
    for (var j = 0; j < relevant.length; j++) {
        var item = relevant[j];
        floats = floats || item.floating === true;
        if (!item.floating) tiled++;
        fullscreen = fullscreen || ((Number(item.fullscreen || 0) & 2) !== 0);
        var size = item.size || [0, 0];
        var at = item.at || [0, 0];
        var x = at[0] - Number(mi.x || 0);
        var y = at[1] - Number(mi.y || 0);
        // Includes ordinary tiled/maximized windows and modest native gaps.
        covered = covered || (x <= width * .06 && y <= height * .08
            && x + size[0] >= width * .94 && y + size[1] >= height * .92);
    }
    var kind = fullscreen ? "fullscreen" : covered ? "covered"
        : tiled > 0 ? "tiled" : relevant.length ? "floating" : "empty";
    return {kind: kind, visible: !fullscreen && !covered && tiled === 0,
        count: relevant.length, floating: floats, workspace: ws};
}

// Logical compositor coordinates, including external monitors at negative origins.
function pointerInBar(monitor, screen, edge, thickness, x, y) {
    if (!monitor || !screen || typeof x !== "number" || typeof y !== "number"
            || !isFinite(x) || !isFinite(y)) return false;
    var origin = monitor.lastIpcObject || {};
    x -= Number(origin.x || 0);
    y -= Number(origin.y || 0);
    if (x < 0 || y < 0 || x >= screen.width || y >= screen.height) return false;
    if (edge === "top") return y < thickness;
    if (edge === "bottom") return y >= screen.height - thickness;
    if (edge === "left") return x < thickness;
    if (edge === "right") return x >= screen.width - thickness;
    return false;
}
