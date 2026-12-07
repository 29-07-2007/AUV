import networkx as nx


class NetworkVisualization:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.graph.add_node("Ship", role="Command Center")
        self.graph.add_node("AUV", role="Vehicle")
        self.graph.add_edge("Ship", "AUV", status="Active")
        self.graph.add_edge("AUV", "Ship", status="Active")

    def update_link(self, active=True, delayed=False, packet_loss=False):
        status = "Active"
        if packet_loss:
            status = "Packet Loss"
        elif delayed:
            status = "Delayed"
        self.graph["Ship"]["AUV"]["status"] = status
        self.graph["AUV"]["Ship"]["status"] = status

    def get_edge_status(self):
        return self.graph["Ship"]["AUV"]["status"]
