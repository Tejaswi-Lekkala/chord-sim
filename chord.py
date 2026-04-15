import random
import math

class Node:
    def __init__(self, node_id, m):
        self.id = node_id
        self.m = m
        self.finger_table = []
        self.successor = None

    def __repr__(self):
        return f"Node({self.id})"


class ChordRing:
    def __init__(self, m):
        self.m = m
        self.size = 2 ** m
        self.nodes = []

    def add_node(self, node_id):
        node = Node(node_id, self.m)
        self.nodes.append(node)
        self.nodes.sort(key=lambda x: x.id)
        self.update_successors()
        self.build_finger_tables()

    def update_successors(self):
        n = len(self.nodes)
        for i in range(n):
            self.nodes[i].successor = self.nodes[(i + 1) % n]

    def find_successor(self, key):
        for node in self.nodes:
            if node.id >= key:
                return node
        return self.nodes[0]

    def build_finger_tables(self):
        for node in self.nodes:
            node.finger_table = []
            for i in range(self.m):
                start = (node.id + 2 ** i) % self.size
                successor = self.find_successor(start)
                node.finger_table.append(successor)

    def closest_preceding_node(self, node, key):
        for finger in reversed(node.finger_table):
            if node.id < finger.id < key:
                return finger
        return node.successor

    def lookup(self, start_node, key):
        hops = [start_node.id]
        current = start_node

        while True:
            if current.id == key:
                break

            successor = self.find_successor(key)
            if current.id < key <= successor.id:
                hops.append(successor.id)
                break

            next_node = self.closest_preceding_node(current, key)
            if next_node == current:
                next_node = current.successor

            current = next_node
            hops.append(current.id)

        return hops