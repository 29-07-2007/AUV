from pyqtgraph import PlotWidget, GraphicsLayoutWidget, PlotCurveItem
from PyQt6.QtWidgets import QVBoxLayout, QWidget
import time


class RollingBuffer:
    def __init__(self, maxlen=1000):
        self.maxlen = maxlen
        self.x = []
        self.y = []

    def append(self, x, y):
        self.x.append(x)
        self.y.append(y)
        if len(self.x) > self.maxlen:
            self.x.pop(0)
            self.y.pop(0)


class GraphPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        self.graph_widget = GraphicsLayoutWidget()
        self.depth_plot = self.graph_widget.addPlot(title="Depth vs Time")
        self.graph_widget.nextRow()
        self.signal_plot = self.graph_widget.addPlot(title="Signal Strength vs Time")
        self.graph_widget.nextRow()
        self.distance_plot = self.graph_widget.addPlot(title="Distance vs Time")
        self.graph_widget.nextRow()
        self.battery_plot = self.graph_widget.addPlot(title="Battery vs Time")
        self.graph_widget.nextRow()
        self.packet_loss_plot = self.graph_widget.addPlot(title="Packet Loss Events")
        self.graph_widget.nextRow()
        self.latency_plot = self.graph_widget.addPlot(title="Communication Latency")

        self.depth_plot.showGrid(x=True, y=True)
        self.signal_plot.showGrid(x=True, y=True)
        self.distance_plot.showGrid(x=True, y=True)
        self.battery_plot.showGrid(x=True, y=True)
        self.packet_loss_plot.showGrid(x=True, y=True)
        self.latency_plot.showGrid(x=True, y=True)

        layout.addWidget(self.graph_widget)
        # data buffers and curves
        self.start_time = time.time()
        self.depth_buf = RollingBuffer()
        self.signal_buf = RollingBuffer()
        self.distance_buf = RollingBuffer()
        self.battery_buf = RollingBuffer()

        self.depth_curve = PlotCurveItem(pen='c')
        self.signal_curve = PlotCurveItem(pen='y')
        self.distance_curve = PlotCurveItem(pen='m')
        self.battery_curve = PlotCurveItem(pen='g')

        self.depth_plot.addItem(self.depth_curve)
        self.signal_plot.addItem(self.signal_curve)
        self.distance_plot.addItem(self.distance_curve)
        self.battery_plot.addItem(self.battery_curve)

    def add_telemetry_point(self, data: dict):
        t = time.time() - self.start_time
        self.depth_buf.append(t, data.get('depth', 0.0))
        self.signal_buf.append(t, 0 if data.get('signal') is None else 1.0)
        self.distance_buf.append(t, data.get('distance', 0.0))
        self.battery_buf.append(t, data.get('battery', 0.0))

        self.depth_curve.setData(self.depth_buf.x, self.depth_buf.y)
        self.signal_curve.setData(self.signal_buf.x, self.signal_buf.y)
        self.distance_curve.setData(self.distance_buf.x, self.distance_buf.y)
        self.battery_curve.setData(self.battery_buf.x, self.battery_buf.y)
