import networkx as nx
import matplotlib.pyplot as plt
# from dagviz import visualize_dag

NETWORK_OPS = {
    'node_color': 'blue',
    'node_size': 100,
    'width': 3,
    'arrowstyle': '-|>',
    'arrowsize': 12,
}

# g1 = nx.DiGraph()
# # Creates the graph to visualize
# # If the graph contains cycles (i.e., not a DAG), visualization fails
# g1.add_nodes_from([0, 1, 2, 3, 4, 5])
# g1.add_edges_from([(0, 1), (0, 2), (1, 2), (1, 3), (1, 5), (2, 4), (0, 4), (2, 3)])
# nx.draw_networkx(g1, arrows=True, **NETWORK_OPS)
# plt.savefig("graph1.png")
# plt.clf()

fake_repo_dict = {
    "A": ["B"], 
    "B": ["C"],
    "C": ["D", "E", "F"],
    "D": ["F"],
    "E": ["F"]
}

g2 = nx.DiGraph(fake_repo_dict)

nx.draw_networkx(g2, arrows=True, **NETWORK_OPS)
plt.savefig("graph2.png")
plt.clf()

# input()