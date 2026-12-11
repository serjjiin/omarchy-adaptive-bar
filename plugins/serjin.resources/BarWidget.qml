import QtQuick
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "metrics" as Metrics

BarWidget {
    id: root
    moduleName: "serjin.resources"
    implicitWidth: indicators.implicitWidth
    implicitHeight: indicators.implicitHeight
    Translations { id: strings; directory: Qt.resolvedUrl("i18n") }
    function number(value, decimals) { return Commons.I18n.formatNumber(value, decimals); }
    function inspect() { if (bar) bar.run("xdg-terminal-exec -e btop"); }
    readonly property var memory: Metrics.Stats.memory
    readonly property var cpu: Metrics.Stats.cpuPercent
    readonly property var temperature: Metrics.Stats.temperature

    Grid {
        id: indicators
        columns: root.vertical ? 1 : 3
        spacing: 0
        WidgetButton {
            bar: root.bar
            fixedWidth: root.vertical ? root.barSize : Style.space(72)
            fixedHeight: root.barSize
            text: root.vertical ? "󰍛" : "󰍛 " + (root.memory ? root.number(root.memory.usedGiB, 1) + "G" : "—")
            active: Metrics.Stats.memoryWarning
            tooltipText: (root.memory ? strings.t("memory.details").arg(root.number(root.memory.usedGiB, 1)).arg(root.number(root.memory.totalGiB, 1)).arg(root.number(root.memory.percent, 0)).arg(root.number(root.memory.availableGiB, 1)) : strings.t("unavailable")) + "\n" + strings.t("inspect")
            onPressed: function(button) { if (button === Qt.LeftButton) root.inspect(); }
        }
        WidgetButton {
            bar: root.bar
            fixedWidth: root.vertical ? root.barSize : Style.space(60)
            fixedHeight: root.barSize
            text: root.vertical ? "󰻠" : "󰻠 " + (root.cpu !== null ? root.number(root.cpu, 0) + "%" : "—")
            tooltipText: (root.cpu !== null ? strings.t("cpu.details").arg(root.number(root.cpu, 0)) : strings.t("unavailable")) + "\n" + strings.t("inspect")
            onPressed: function(button) { if (button === Qt.LeftButton) root.inspect(); }
        }
        WidgetButton {
            bar: root.bar
            fixedWidth: root.vertical ? root.barSize : Style.space(60)
            fixedHeight: root.barSize
            text: root.vertical ? "󰔏" : "󰔏 " + (root.temperature !== null ? root.number(root.temperature, 0) + "°" : "—")
            active: Metrics.Stats.temperatureWarning
            tooltipText: (root.temperature !== null ? strings.t("temperature.details").arg(root.number(root.temperature, 0)) : strings.t("temperature.unavailable")) + "\n" + strings.t("inspect")
            onPressed: function(button) { if (button === Qt.LeftButton) root.inspect(); }
        }
    }
    ShellIpc {
        target: "serjin.resources"
        function diagnostics(): string {
            return JSON.stringify({memory: root.memory, cpu: root.cpu, temperature: root.temperature,
                sensor: Metrics.Stats.temperaturePath});
        }
    }
}
