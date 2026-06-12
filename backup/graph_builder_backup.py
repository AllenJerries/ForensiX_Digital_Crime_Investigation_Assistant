import os
import networkx as nx
from pyvis.network import Network


def build_network_html(entities, output_dir, case_id, crime_result=None):
    os.makedirs(output_dir, exist_ok=True)
    G = nx.Graph()

    G.add_node(case_id, label=case_id, group="case")

    if crime_result:
        crime = crime_result.get("crime_type", "Crime Pattern")
        G.add_node(crime, label=crime, group="crime")
        G.add_edge(case_id, crime)

    categories = {
        "Persons": entities.get("persons", []),
        "Phones": entities.get("phones", []),
        "Emails": entities.get("emails", []),
        "Money": entities.get("money", []),
        "URLs": entities.get("urls", []),
        "Keywords": entities.get("suspicious_keywords", []),
        "Locations": entities.get("locations", [])
    }

    for category, values in categories.items():
        if not values:
            continue
        G.add_node(category, label=category, group="category")
        G.add_edge(case_id, category)
        for value in values:
            G.add_node(value, label=value, group=category.lower())
            G.add_edge(category, value)

    net = Network(height="620px", width="100%", bgcolor="#111111", font_color="white")
    net.from_nx(G)
    net.toggle_physics(True)

    html_path = os.path.join(output_dir, f"{case_id}_network.html")
    net.save_graph(html_path)
    return html_path
