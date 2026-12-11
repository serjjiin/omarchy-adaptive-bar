import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import Quickshell.Wayland
import qs.Commons
import qs.Ui
import "file:///usr/share/omarchy/shell/plugins/bar" as Native
import "Policy.js" as Policy

// Inherit the installed bar; its widgets, panels, menus and drag behavior
// continue to come directly from the Omarchy package, not from a frozen copy.
Native.Bar {
    id: automaticBar

    property var nativeVariant: null
    function discoverNativeVariant() {
        for (var i = 0; i < automaticBar.data.length; i++) {
            var object = automaticBar.data[i];
            if (!object || object === controllers || !("instances" in object)) continue;
            var instances = object.instances;
            for (var j = 0; j < instances.length; j++) {
                if (instances[j] && "surfaceThickness" in instances[j]) { nativeVariant = object; return; }
            }
        }
    }
    Component.onCompleted: discoverNativeVariant()
    Timer {
        interval: 100
        repeat: true
        running: automaticBar.nativeVariant === null
        onTriggered: automaticBar.discoverNativeVariant()
    }
    readonly property var automaticSurfaces: nativeVariant ? nativeVariant.instances : []
    readonly property bool hasFloatingWindows: controllers.instances.some(function(c) { return c.context.floating; })

    // Coalesce the compositor's bursts rather than spawning polling commands.
    Timer {
        id: refreshLater
        interval: 60
        onTriggered: { Hyprland.refreshMonitors(); Hyprland.refreshWorkspaces(); Hyprland.refreshToplevels(); }
    }
    Connections {
        target: Hyprland
        function onRawEvent(event) {
            if (/^(workspace|focusedmon|openwindow|closewindow|movewindow|changefloatingmode|fullscreen|pin|monitoradded|monitorremoved|configreloaded|activespecial)/.test(String(event.name)))
                refreshLater.restart();
        }
    }
    // Geometry-only dragging has no dedicated compositor IPC event. Refresh
    // only while floating windows exist; empty/tiled desktops have no poller.
    Timer {
        interval: 1000
        repeat: true
        running: automaticBar.hasFloatingWindows
        onTriggered: Hyprland.refreshToplevels()
    }

    Component { id: hoverFactory; HoverHandler {} }
    Component { id: islandBackgroundFactory; IslandBackgrounds {} }

    Variants {
        id: controllers
        model: automaticBar.automaticSurfaces
        delegate: Component {
            Scope {
                id: control
                required property var modelData
                readonly property var panel: modelData
                readonly property var monitor: panel.screen ? Hyprland.monitorFor(panel.screen) : null
                readonly property var context: Policy.classify(monitor, panel.screen, Hyprland.toplevels.values)
                property var hover: null
                property var islandBackgrounds: null
                property int decorationAttempts: 0
                function decorateBar() {
                    decorationAttempts++;
                    var children = panel.contentItem.children;
                    for (var i = 0; i < children.length; i++) {
                        var item = children[i];
                        var fills = 0;
                        for (var j = 0; j < item.children.length; j++) {
                            if ("color" in item.children[j] && "radius" in item.children[j]) fills++;
                        }
                        if (fills >= 2) {
                            islandBackgrounds = islandBackgroundFactory.createObject(item,
                                {barHost: automaticBar, barPanel: panel});
                            return;
                        }
                    }
                }
                Timer {
                    interval: 100
                    repeat: true
                    running: control.islandBackgrounds === null && control.decorationAttempts < 20
                    onTriggered: control.decorateBar()
                }
                property bool revealed: false
                readonly property bool pointerOver: !!hover && hover.hovered
                readonly property bool popupOpen: automaticBar.activePopout !== null || automaticBar.barDragSource !== null || automaticBar.barMoveActive
                readonly property bool suppressed: automaticBar.barHidden || automaticBar.sessionLocked || panel.underFullscreen || context.kind === "fullscreen"
                readonly property bool shown: !suppressed && (context.visible || revealed || pointerOver || popupOpen)

                function postponeHide() {
                    if (pointerOver || sensorHover.hovered || popupOpen) hideLater.stop();
                    else if (revealed) hideLater.restart();
                }
                onPointerOverChanged: {
                    if (pointerOver) revealed = true;
                    postponeHide();
                }
                onPopupOpenChanged: {
                    if (popupOpen) revealed = true;
                    postponeHide();
                }
                onSuppressedChanged: if (suppressed) {
                    revealed = false; hideLater.stop();
                    workspacePeekActive = false; workspacePeekTimer.stop();
                }
                readonly property int workspaceId: context.workspace || 0
                property int previousWorkspace: 0
                property bool workspacePeekActive: false
                readonly property bool workspacePeekShown: !suppressed && !shown && workspacePeekActive
                onWorkspaceIdChanged: {
                    if (previousWorkspace > 0 && workspaceId > 0 && workspaceId !== previousWorkspace) {
                        workspacePeekActive = true;
                        workspacePeekTimer.restart();
                    }
                    previousWorkspace = workspaceId;
                    if (!context.visible && !pointerOver && !popupOpen) revealed = false;
                }
                Component.onCompleted: {
                    previousWorkspace = workspaceId;
                    hover = hoverFactory.createObject(panel.contentItem);
                    // Always overlay: revealing the bar never moves a window.
                    panel.margins.top = Qt.binding(function() { return !control.shown && panel.surfaceEdge === "top" ? -panel.surfaceThickness : (panel.surfaceEdge === "top" ? 2 : 0); });
                    panel.margins.bottom = Qt.binding(function() { return !control.shown && panel.surfaceEdge === "bottom" ? -panel.surfaceThickness : (panel.surfaceEdge === "bottom" ? 2 : 0); });
                    panel.margins.left = Qt.binding(function() { return !control.shown && panel.surfaceEdge === "left" ? -panel.surfaceThickness : (panel.surfaceEdge === "left" ? 2 : 0); });
                    panel.margins.right = Qt.binding(function() { return !control.shown && panel.surfaceEdge === "right" ? -panel.surfaceThickness : (panel.surfaceEdge === "right" ? 2 : 0); });
                    refreshLater.restart();
                }
                Timer {
                    id: workspacePeekTimer
                    interval: 2000
                    onTriggered: {
                        if (workspaceIsland.pointerOver && control.workspacePeekShown) restart();
                        else control.workspacePeekActive = false;
                    }
                }
                WorkspacePeek {
                    id: workspaceIsland
                    barHost: automaticBar
                    barPanel: control.panel
                    active: control.workspacePeekShown
                }
                CenterAlignment {
                    barHost: automaticBar
                    barPanel: control.panel
                }
                Binding { target: control.panel; property: "exclusionMode"; value: ExclusionMode.Ignore }
                Binding { target: control.panel; property: "exclusiveZone"; value: 0 }
                Component.onDestruction: {
                    if (hover) hover.destroy();
                    if (islandBackgrounds) islandBackgrounds.destroy();
                }
                Timer {
                    id: hideLater
                    interval: 800 // Interaction grace period, independent of animation settings.
                    onTriggered: {
                        if (control.pointerOver || sensorHover.hovered || control.popupOpen) return;
                        // A stationary cursor can miss Qt's hover event when the
                        // edge surface hands it to the newly revealed bar.
                        // Check locally before hiding, with no child process.
                        cursorCheck.connected = true;
                        cursorTimeout.restart();
                    }
                }
                Socket {
                    id: cursorCheck
                    path: Quickshell.env("XDG_RUNTIME_DIR") + "/hypr/" + Quickshell.env("HYPRLAND_INSTANCE_SIGNATURE") + "/.socket.sock"
                    onConnectionStateChanged: if (connected) { write("j/cursorpos"); flush(); }
                    parser: SplitParser {
                        splitMarker: "}"
                        onRead: function(data) {
                            cursorTimeout.stop();
                            cursorCheck.connected = false;
                            if (control.suppressed || !control.revealed) return;
                            try {
                                var point = JSON.parse(data + "}");
                                var inside = Policy.pointerInBar(control.monitor, control.panel.screen,
                                    control.panel.surfaceEdge, control.panel.surfaceThickness, point.x, point.y);
                                if (inside || control.pointerOver || control.popupOpen) hideLater.restart();
                                else control.revealed = false;
                            } catch (e) { control.revealed = false; }
                        }
                    }
                }
                Timer {
                    id: cursorTimeout
                    interval: 250
                    onTriggered: {
                        cursorCheck.connected = false;
                        if (!control.pointerOver && !control.popupOpen) control.revealed = false;
                    }
                }
                Timer {
                    id: revealLater
                    interval: 130
                    onTriggered: if (sensorHover.hovered && !control.suppressed) control.revealed = true;
                }
                PanelWindow {
                    id: sensor
                    screen: control.panel.screen
                    visible: !control.suppressed && !control.shown
                    color: "transparent"
                    exclusionMode: ExclusionMode.Ignore
                    exclusiveZone: 0
                    WlrLayershell.namespace: "serjin-auto-bar-edge"
                    WlrLayershell.layer: WlrLayer.Overlay
                    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                    anchors {
                        top: control.panel.surfaceEdge === "top" || control.panel.surfaceVertical
                        bottom: control.panel.surfaceEdge === "bottom" || control.panel.surfaceVertical
                        left: control.panel.surfaceEdge === "left" || !control.panel.surfaceVertical
                        right: control.panel.surfaceEdge === "right" || !control.panel.surfaceVertical
                    }
                    implicitWidth: control.panel.surfaceVertical ? 2 : 0
                    implicitHeight: control.panel.surfaceVertical ? 0 : 2
                    HoverHandler {
                        id: sensorHover
                        onHoveredChanged: {
                            if (hovered) revealLater.restart();
                            else { revealLater.stop(); control.postponeHide(); }
                        }
                    }
                }
            }
        }
    }
    IpcHandler {
        target: "serjin.auto-bar"
        function diagnostics(): string {
            return JSON.stringify(controllers.instances.map(function(c) {
                return {screen: c.panel.screen.name, context: c.context, shown: c.shown,
                    hovered: c.pointerOver, revealed: c.revealed, popup: c.popupOpen,
                    workspacePeek: c.workspacePeekShown,
                    islands: c.islandBackgrounds ? c.islandBackgrounds.boxes : [],
                    hidden: automaticBar.barHidden, suppressed: c.suppressed,
                    exclusion: c.panel.exclusionMode, zone: c.panel.exclusiveZone, ignore: ExclusionMode.Ignore, margin: c.panel.margins.top};
            }));
        }
    }
}
