pragma Singleton
import QtQuick
import Quickshell.Io
import "Parse.js" as Parse

QtObject {
    id: stats
    property var memory: null
    property var previousCpu: null
    property var cpuPercent: null
    property var temperature: null
    property int memoryHighSamples: 0
    property int temperatureHighSamples: 0
    readonly property bool memoryWarning: memoryHighSamples >= 3
    readonly property bool temperatureWarning: temperatureHighSamples >= 3
    property string temperaturePath: ""

    // Shared between all copies of the widget and all monitors. No shell
    // commands or external sampling processes are spawned on each tick.
    property Timer sampler: Timer {
        interval: 5000
        repeat: true
        running: true
        onTriggered: {
            meminfo.reload(); cpu.reload();
            if (stats.temperaturePath !== "") thermal.reload();
        }
    }
    property Timer warmup: Timer {
        interval: 1000
        running: true
        onTriggered: cpu.reload()
    }
    property FileView meminfo: FileView {
        path: "/proc/meminfo"
        printErrors: false
        onLoaded: {
            stats.memory = Parse.memory(text());
            stats.memoryHighSamples = stats.memory && stats.memory.percent >= 90 ? stats.memoryHighSamples + 1 : 0;
        }
        onLoadFailed: { stats.memory = null; stats.memoryHighSamples = 0; }
    }
    property FileView cpu: FileView {
        path: "/proc/stat"
        printErrors: false
        onLoaded: {
            var current = Parse.cpu(text());
            stats.cpuPercent = Parse.cpuPercent(stats.previousCpu, current);
            stats.previousCpu = current;
        }
        onLoadFailed: { stats.cpuPercent = null; stats.previousCpu = null; }
    }
    property FileView thermal: FileView {
        path: stats.temperaturePath
        printErrors: false
        onLoaded: {
            stats.temperature = Parse.temperature(text());
            stats.temperatureHighSamples = stats.temperature !== null && stats.temperature >= 85 ? stats.temperatureHighSamples + 1 : 0;
        }
        onLoadFailed: { stats.temperature = null; stats.temperatureHighSamples = 0; }
    }
    property Process discovery: Process {
        command: ["python3", decodeURIComponent(Qt.resolvedUrl("discover-temperature.py").toString().replace(/^file:\/\//, ""))]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var path = JSON.parse(text).path;
                    if (typeof path === "string" && /^\/sys\/class\/hwmon\/hwmon\d+\/temp\d+_input$/.test(path)) stats.temperaturePath = path;
                } catch (e) { stats.temperaturePath = ""; }
            }
        }
    }
}
