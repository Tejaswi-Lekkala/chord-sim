import streamlit as st
import simpy
import random
import networkx as nx
import matplotlib.pyplot as plt
from chord import ChordRing

st.title("Chord Protocol Simulation")

# Sidebar inputs
m = st.sidebar.slider("Identifier bits (m)", 3, 6, 4)
num_nodes = st.sidebar.slider("Number of Nodes", 3, 10, 5)

# Initialize ring
ring = ChordRing(m)

# Generate unique node IDs
node_ids = random.sample(range(2**m), num_nodes)
for nid in node_ids:
    ring.add_node(nid)

st.subheader("Nodes in Ring")
st.write(sorted(node_ids))

# Select node
selected_node_id = st.selectbox("Select Node", sorted(node_ids))
selected_node = next(n for n in ring.nodes if n.id == selected_node_id)

# Show finger table
st.subheader("Finger Table")
for i, finger in enumerate(selected_node.finger_table):
    st.write(f"Entry {i}: Node {finger.id}")

# Lookup simulation
key = st.number_input("Enter key to lookup", 0, 2**m - 1, 3)

if st.button("Run Lookup"):
    start_node = selected_node
    hops = ring.lookup(start_node, key)

    st.subheader("Lookup Path")
    st.write(" → ".join(map(str, hops)))

    st.write(f"Total hops: {len(hops) - 1}")

    # Visualization
    G = nx.DiGraph()

    for node in ring.nodes:
        G.add_node(node.id)

    for node in ring.nodes:
        G.add_edge(node.id, node.successor.id)

    pos = nx.circular_layout(G)

    plt.figure()
    nx.draw(G, pos, with_labels=True, node_size=1000)

    # Highlight lookup path
    path_edges = [(hops[i], hops[i+1]) for i in range(len(hops)-1)]
    nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='r', width=2)

    st.pyplot(plt)

# SimPy simulation for delay
st.subheader("Simulated Latency")

def simulate_lookup(env, hops):
    for i in range(len(hops)-1):
        yield env.timeout(1)
        st.write(f"Hop from {hops[i]} → {hops[i+1]} at time {env.now}")

if st.button("Simulate with Delay"):
    env = simpy.Environment()
    hops = ring.lookup(selected_node, key)
    env.process(simulate_lookup(env, hops))
    env.run()