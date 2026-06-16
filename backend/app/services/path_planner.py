import networkx as nx

def shortest_path(
    graph,
    start,
    goal
):

    return nx.astar_path(
        graph,
        start,
        goal
    )