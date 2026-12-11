import QtQuick
import qs.Commons

// Only replace the native full-width fills. Widget instances, gestures,
// popups and their anchoring remain owned by the installed Omarchy bar.
Item {
    id: decoration
    required property var barHost
    required property var barPanel
    anchors.fill: parent
    z: -1
    readonly property var nativeFills: {
        var result = [];
        for (var i = 0; i < parent.children.length; i++) {
            var child = parent.children[i];
            if (child !== decoration && "color" in child && "radius" in child) result.push(child);
        }
        return result;
    }
    readonly property var boxes: {
        var groups = {};
        var slots = barHost.moduleSlots;
        var vertical = barPanel.surfaceVertical;
        for (var i = 0; i < slots.length; i++) {
            var slot = slots[i];
            if (!slot || !slot.visible || slot.width <= 0 || slot.height <= 0
                    || !slot.activeItem || slot.region === "tray"
                    || !barHost.sameWindow(barHost.slotWindow(slot), barPanel)) continue;
            var group = slot.region === "left" ? "left" : slot.region === "right" ? "right" : "center";
            // mapToItem alone doesn't subscribe to ancestor layout changes.
            // Read the path too so an expanding tray or widget updates the fill.
            var ancestor = slot;
            var layoutDependency = 0;
            while (ancestor && ancestor !== decoration.parent) {
                layoutDependency += ancestor.x + ancestor.y + ancestor.width + ancestor.height;
                ancestor = ancestor.parent;
            }
            var point = slot.mapToItem(decoration, 0, 0);
            var start = vertical ? point.y : point.x;
            var end = start + (vertical ? slot.height : slot.width);
            if (!groups[group]) groups[group] = {group: group, start: start, end: end};
            else {
                groups[group].start = Math.min(groups[group].start, start);
                groups[group].end = Math.max(groups[group].end, end);
            }
        }
        var length = vertical ? height : width;
        var padding = Style.space(6);
        return Object.keys(groups).map(function(key) {
            var box = groups[key];
            var start = Math.max(Style.space(2), Math.floor(box.start - padding));
            var end = Math.min(length - Style.space(2), Math.ceil(box.end + padding));
            return {group: key, start: start, size: Math.max(0, end - start)};
        });
    }
    Repeater {
        model: decoration.nativeFills
        delegate: Item {
            required property var modelData
            Binding { target: modelData; property: "visible"; value: false }
        }
    }
    Repeater {
        model: decoration.boxes
        delegate: Rectangle {
            required property var modelData
            x: decoration.barPanel.surfaceVertical ? 0 : modelData.start
            y: decoration.barPanel.surfaceVertical ? modelData.start : 0
            width: decoration.barPanel.surfaceVertical ? decoration.width : modelData.size
            height: decoration.barPanel.surfaceVertical ? modelData.size : decoration.height
            radius: Style.space(6)
            color: decoration.barHost.background
        }
    }
}
