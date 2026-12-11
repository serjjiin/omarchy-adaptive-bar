import QtQuick
import qs.Commons
import "CenterMath.js" as CenterMath

QtObject {
    id: alignment
    required property var barHost
    required property var barPanel
    readonly property var box: barHost.centerBoxFor(barPanel)
    readonly property bool vertical: barPanel.surfaceVertical
    readonly property bool dragging: barHost.barDragSource !== null || barHost.barMoveActive
    property bool initialized: false
    property bool motionReady: false
    property real alignedX: 0
    property real alignedY: 0

    readonly property var geometry: {
        if (!box || !box.parent) return null;
        var sections = box.parent;
        var leading = 0;
        var trailing = 0;
        for (var i = 0; i < sections.children.length; i++) {
            var child = sections.children[i];
            if (!("region" in child)) continue;
            if (child.region === "centerBegin") leading = vertical ? child.height : child.width;
            if (child.region === "centerEnd") trailing = vertical ? child.height : child.width;
        }
        var length = vertical ? sections.height : sections.width;
        var startLimit = Style.space(8);
        var endLimit = length - Style.space(8);
        var slots = barHost.moduleSlots;
        for (var j = 0; j < slots.length; j++) {
            var slot = slots[j];
            if (!slot || !slot.visible || slot.width <= 0 || slot.height <= 0
                    || (slot.region !== "left" && slot.region !== "right")
                    || !barHost.sameWindow(barHost.slotWindow(slot), barPanel)) continue;
            var ancestor = slot;
            var dependency = 0;
            while (ancestor) {
                dependency += ancestor.x + ancestor.y + ancestor.width + ancestor.height;
                ancestor = ancestor.parent;
            }
            var point = slot.mapToItem(sections, 0, 0);
            var start = vertical ? point.y : point.x;
            var end = start + (vertical ? slot.height : slot.width);
            if (slot.region === "left") startLimit = Math.max(startLimit, end + Style.space(24));
            else endLimit = Math.min(endLimit, start - Style.space(24));
        }
        var position = CenterMath.boxPosition(length, leading, vertical ? box.height : box.width,
            trailing, startLimit, endLimit);
        return {x: vertical ? 0 : position, y: vertical ? position : 0};
    }

    function synchronize() {
        // A moving drop target must not chase the pointer. Native drag rooms
        // keep their geometry until release; then the whole group settles.
        if (!geometry || dragging) return;
        alignedX = geometry.x;
        alignedY = geometry.y;
        initialized = true;
        motionReady = true;
    }
    onGeometryChanged: synchronize()
    onDraggingChanged: if (!dragging) Qt.callLater(synchronize)
    onBoxChanged: { initialized = false; motionReady = false; Qt.callLater(synchronize); }
    Component.onCompleted: Qt.callLater(synchronize)

    Behavior on alignedX {
        enabled: alignment.motionReady && !alignment.dragging && alignment.barHost.activePopout === null
        NumberAnimation { duration: Style.duration(180); easing.type: Easing.OutCubic }
    }
    Behavior on alignedY {
        enabled: alignment.motionReady && !alignment.dragging && alignment.barHost.activePopout === null
        NumberAnimation { duration: Style.duration(180); easing.type: Easing.OutCubic }
    }
    property Binding horizontalBinding: Binding {
        target: alignment.box
        property: "x"
        value: alignment.alignedX
        when: alignment.initialized && !alignment.vertical && !!alignment.box
            && !alignment.box.parent.besideRight
        restoreMode: Binding.RestoreBindingOrValue
    }
    property Binding verticalBinding: Binding {
        target: alignment.box
        property: "y"
        value: alignment.alignedY
        when: alignment.initialized && alignment.vertical && !!alignment.box
            && !alignment.box.parent.besideRight
        restoreMode: Binding.RestoreBindingOrValue
    }
}
