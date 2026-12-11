import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Commons
import "file:///usr/share/omarchy/shell/plugins/bar/widgets" as NativeWidgets

// Reuse Omarchy's workspace buttons, monitor mapping and layout indicator.
PanelWindow {
    id: island
    required property var barHost
    required property var barPanel
    required property bool active
    screen: barPanel.screen
    visible: active
    color: "transparent"
    exclusionMode: ExclusionMode.Ignore
    exclusiveZone: 0
    WlrLayershell.namespace: "serjin-workspace-peek"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
    readonly property bool pointerOver: islandHover.hovered
    readonly property bool vertical: barPanel.surfaceVertical
    anchors {
        top: barPanel.surfaceEdge !== "bottom"
        bottom: barPanel.surfaceEdge === "bottom"
        left: barPanel.surfaceEdge !== "right"
        right: barPanel.surfaceEdge === "right"
    }
    margins {
        top: barPanel.surfaceEdge === "top" ? 2 : (island.vertical ? Style.space(8) : 0)
        bottom: barPanel.surfaceEdge === "bottom" ? 2 : 0
        left: barPanel.surfaceEdge === "left" ? 2 : (!island.vertical ? Style.space(8) : 0)
        right: barPanel.surfaceEdge === "right" ? 2 : 0
    }
    implicitWidth: vertical ? Math.max(barPanel.surfaceThickness, workspaces.implicitWidth) : workspaces.implicitWidth + Style.space(12)
    implicitHeight: vertical ? workspaces.implicitHeight + Style.space(12) : Math.max(barPanel.surfaceThickness, workspaces.implicitHeight)
    Rectangle {
        anchors.fill: parent
        radius: Style.space(6)
        color: island.barHost.background
    }
    NativeWidgets.Workspaces {
        id: workspaces
        anchors.centerIn: parent
        width: implicitWidth
        height: implicitHeight
        bar: island.barHost
    }
    HoverHandler { id: islandHover }
}
