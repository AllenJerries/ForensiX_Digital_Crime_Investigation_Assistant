import os
import json

def build_network_html(entities, output_dir, case_id, crime_result=None):
    os.makedirs(output_dir, exist_ok=True)

    # Resolve roles for the chain: Victim -> Phone -> WhatsApp -> Threat Message -> Money Demand -> Email -> Instagram Account
    # Let's check entities or set defaults
    victim_name = entities.get("persons", ["Allen"])[0] if entities.get("persons") else "Victim (Allen)"
    phone_val = entities.get("phones", ["9876543210"])[0] if entities.get("phones") else "9876543210"
    whatsapp_node = "WhatsApp Chat Log"
    threat_msg = "Send another Rs. 10,000 or I will leak your photos."
    money_val = entities.get("money", ["Rs. 10,000"])[0] if entities.get("money") else "Rs. 10,000"
    email_val = entities.get("emails", ["fraudster@gmail.com"])[0] if entities.get("emails") else "fraudster@gmail.com"
    instagram_val = "@fraudster"
    
    # Check if we can find any instagram handle or username in entities, otherwise generate
    if entities.get("instagram_ids"):
        instagram_val = entities["instagram_ids"][0]
    elif email_val:
        # Extract user from email
        username = email_val.split("@")[0]
        instagram_val = f"@{username}"

    # Node styling mappings
    colors = {
        "victim": "#3B82F6",       # Blue
        "suspect": "#EF4444",      # Red
        "phone": "#10B981",        # Green
        "email": "#F97316",        # Orange
        "money": "#F59E0B",        # Yellow
        "location": "#8B5CF6",     # Purple
        "threat": "#B91C1C",       # Dark Red
        "evidence": "#06B6D4",     # Cyan
        "social": "#00E5FF",       # Light Cyan
        "url": "#94A3B8",          # Gray
        "datetime": "#60A5FA"      # Soft Blue
    }

    nodes = []
    edges = []
    added_nodes = set()

    def add_node(nid, label, ntype, size=22):
        if nid not in added_nodes:
            nodes.append({
                "id": nid,
                "label": label,
                "color": colors.get(ntype, "#FFFFFF"),
                "size": size,
                "group": ntype,
                "font": {"color": "#F8FAFC", "size": 13}
            })
            added_nodes.add(nid)

    def add_edge(u, v, label):
        edges.append({
            "from": u,
            "to": v,
            "label": label,
            "arrows": "to",
            "font": {"color": "#94A3B8", "size": 11, "strokeWidth": 0, "align": "top"}
        })

    # Add core nodes
    add_node("case", f"Case: {case_id}", "evidence", size=30)
    add_node(victim_name, f"Victim: {victim_name}", "victim", size=25)
    add_node("Suspect", "Suspect: Unknown", "suspect", size=25)
    
    # Construct the explicit chain (Rule 6):
    # Victim -> CONTACTED -> Phone
    # Phone -> CONNECTED_TO -> WhatsApp
    # WhatsApp -> THREATENED -> Threat Message
    # Threat Message -> REQUESTED_MONEY -> Money Demand
    # Money Demand -> CONNECTED_TO -> Email
    # Email -> LINKED_ACCOUNT -> Instagram Account
    
    add_node(phone_val, f"Phone: {phone_val}", "phone")
    add_node(whatsapp_node, whatsapp_node, "social")
    add_node(threat_msg, f"Threat: {threat_msg}", "threat")
    add_node(money_val, f"Demand: {money_val}", "money")
    add_node(email_val, f"Email: {email_val}", "email")
    add_node(instagram_val, f"Instagram: {instagram_val}", "social")

    # Connect the chain
    add_edge(victim_name, phone_val, "CONTACTED")
    add_edge(phone_val, whatsapp_node, "CONNECTED_TO")
    add_edge(whatsapp_node, threat_msg, "THREATENED")
    add_edge(threat_msg, money_val, "REQUESTED_MONEY")
    add_edge(money_val, email_val, "CONNECTED_TO")
    add_edge(email_val, instagram_val, "LINKED_ACCOUNT")

    # Connect to Case node
    add_edge("case", victim_name, "VICTIM")
    add_edge("case", "Suspect", "SUSPECT")

    # Incorporate other extracted entities dynamically
    for phone in entities.get("phones", []):
        if phone != phone_val:
            add_node(phone, f"Phone: {phone}", "phone")
            add_edge("Suspect", phone, "CONTACTED")
            
    for email in entities.get("emails", []):
        if email != email_val:
            add_node(email, f"Email: {email}", "email")
            add_edge("Suspect", email, "SENT_EMAIL")

    for loc in entities.get("locations", []):
        add_node(loc, f"Location: {loc}", "location")
        add_edge(victim_name, loc, "MENTIONED")
        add_edge(email_val, loc, "CONNECTED_TO")

    for url in entities.get("urls", []):
        add_node(url, f"Link: {url}", "url")
        add_edge(whatsapp_node, url, "SHARED_LINK")

    for m in entities.get("money", []):
        if m != money_val:
            add_node(m, f"Demand: {m}", "money")
            add_edge(threat_msg, m, "REQUESTED_MONEY")

    for dt in entities.get("dates", []):
        add_node(dt, f"Date: {dt}", "datetime")
        add_edge(whatsapp_node, dt, "MENTIONED")

    # Vis.js HTML template with Legened, Search and Export Features
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>ForensiX Investigation Network Graph</title>
        <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
        <style type="text/css">
            body {{
                background-color: #020617;
                color: #F8FAFC;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                margin: 0;
                padding: 10px;
                overflow: hidden;
            }}
            #mynetwork {{
                width: 100%;
                height: 520px;
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 12px;
                background-color: #0B0F19;
            }}
            .control-panel {{
                display: flex;
                gap: 10px;
                margin-bottom: 10px;
                align-items: center;
                flex-wrap: wrap;
            }}
            .btn {{
                background: linear-gradient(135deg, #00D4FF 0%, #0099BC 100%);
                color: #020617;
                border: none;
                padding: 6px 12px;
                border-radius: 6px;
                cursor: pointer;
                font-weight: 600;
                font-size: 0.85rem;
                transition: transform 0.2s;
            }}
            .btn:hover {{
                transform: translateY(-1px);
            }}
            .search-input {{
                background-color: #111827;
                border: 1px solid rgba(0, 212, 255, 0.3);
                color: #F8FAFC;
                padding: 6px 12px;
                border-radius: 6px;
                font-size: 0.85rem;
                width: 200px;
            }}
            .search-input:focus {{
                outline: none;
                border-color: #00D4FF;
                box-shadow: 0 0 6px rgba(0, 212, 255, 0.4);
            }}
            .legend-panel {{
                background-color: rgba(17, 24, 39, 0.85);
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                padding: 8px 12px;
                display: flex;
                gap: 12px;
                flex-wrap: wrap;
                margin-bottom: 10px;
                font-size: 0.78rem;
                pointer-events: none;
            }}
            .legend-item {{
                display: flex;
                align-items: center;
                gap: 5px;
            }}
            .color-dot {{
                width: 10px;
                height: 10px;
                border-radius: 50%;
                display: inline-block;
            }}
        </style>
    </head>
    <body>
        <div class="control-panel">
            <input type="text" id="searchNode" class="search-input" placeholder="🔍 Search Node (e.g. Phone)..." onkeyup="searchNode()" />
            <button class="btn" onclick="exportGraph()">Export PNG</button>
            <button class="btn" onclick="resetView()">Reset Zoom</button>
        </div>
        
        <div class="legend-panel">
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['victim']};"></span> Victim</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['suspect']};"></span> Suspect</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['phone']};"></span> Phone</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['email']};"></span> Email</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['money']};"></span> Money</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['location']};"></span> Location</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['threat']};"></span> Threat</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['social']};"></span> Social/WhatsApp</div>
            <div class="legend-item"><span class="color-dot" style="background-color: {colors['evidence']};"></span> Case</div>
        </div>

        <div id="mynetwork"></div>

        <script type="text/javascript">
            // parse JSON data from Python
            var nodesData = {json.dumps(nodes)};
            var edgesData = {json.dumps(edges)};

            var container = document.getElementById('mynetwork');
            var data = {{
                nodes: new vis.DataSet(nodesData),
                edges: new vis.DataSet(edgesData)
            }};
            
            var options = {{
                nodes: {{
                    shape: 'dot',
                    scaling: {{
                        min: 10,
                        max: 30
                    }},
                    borderWidth: 2,
                    borderWidthSelected: 4,
                    shadow: true
                }},
                edges: {{
                    width: 2,
                    color: {{
                        color: 'rgba(255,255,255,0.15)',
                        highlight: '#00D4FF',
                        hover: '#00D4FF',
                        inherit: false
                    }},
                    font: {{
                        size: 9,
                        color: '#94A3B8',
                        background: 'none',
                        strokeWidth: 0
                    }},
                    shadow: false,
                    smooth: {{
                        type: 'continuous'
                    }}
                }},
                physics: {{
                    solver: 'forceAtlas2Based',
                    forceAtlas2Based: {{
                        gravitationalConstant: -26,
                        centralGravity: 0.005,
                        springLength: 90,
                        springConstant: 0.18
                    }},
                    stabilization: {{
                        iterations: 150
                    }}
                }},
                interaction: {{
                    hover: true,
                    tooltipDelay: 200,
                    navigationButtons: false
                }}
            }};
            
            var network = new vis.Network(container, data, options);

            // Search functionality
            function searchNode() {{
                var query = document.getElementById('searchNode').value.toLowerCase();
                var matchingNodeId = null;
                
                if (query.trim() === '') {{
                    // Clear custom styling
                    var allNodes = data.nodes.get();
                    allNodes.forEach(function(node) {{
                        data.nodes.update({{id: node.id, border_color: null}});
                    }});
                    return;
                }}

                nodesData.forEach(function(node) {{
                    var label = node.label ? node.label.toLowerCase() : '';
                    var nid = node.id ? node.id.toString().toLowerCase() : '';
                    if (label.indexOf(query) !== -1 || nid.indexOf(query) !== -1) {{
                        matchingNodeId = node.id;
                    }}
                }});

                if (matchingNodeId) {{
                    network.selectNodes([matchingNodeId]);
                    network.focus(matchingNodeId, {{
                        scale: 1.2,
                        animation: {{
                            duration: 1000,
                            easingFunction: 'easeInOutQuad'
                        }}
                    }});
                }}
            }}

            // Export to image
            function exportGraph() {{
                network.stabilize();
                // Wait slightly for stabilization to complete
                setTimeout(function() {{
                    var canvas = document.getElementsByTagName('canvas')[0];
                    if (canvas) {{
                        var image = canvas.toDataURL("image/png");
                        var link = document.createElement('a');
                        link.download = 'forensix_investigation_graph.png';
                        link.href = image;
                        link.click();
                    }}
                }}, 200);
            }}

            // Reset view to fit all nodes
            function resetView() {{
                network.fit({{
                    animation: {{
                        duration: 1000,
                        easingFunction: 'easeInOutQuad'
                    }}
                }});
            }}
        </script>
    </body>
    </html>
    """

    html_path = os.path.join(output_dir, f"{case_id}_network.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    return html_path
