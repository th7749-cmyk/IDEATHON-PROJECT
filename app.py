from flask import Flask, render_template, request
import os
import datetime
from werkzeug.utils import secure_filename
from heat_detector import detect_heat_risk
import folium
from folium.plugins import HeatMap

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "static/uploads"

cases = []



@app.route("/")
def dashboard():
    generate_map()
    return render_template("dashboard.html", cases=cases)



@app.route("/map")
def show_map():
    return render_template("map.html")



@app.route("/report", methods=["POST"])
def report():

    location = request.form["location"]
    areatype = request.form["areatype"]
    lat = float(request.form["lat"])
    lon = float(request.form["lon"])
    photo = request.files["photo"]

    filename = datetime.datetime.now().strftime("%Y%m%d%H%M%S") + "_" + secure_filename(photo.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    photo.save(filepath)

    
    risk, edge_percent, green_percent, building_congestion, uhvi_score = detect_heat_risk(filepath)

    
    temp_rise = round((uhvi_score / 100) * 6, 2)

    # Property depreciation logic
    if risk == "High":
        property_risk = "High Depreciation Risk"
    elif risk == "Medium":
        property_risk = "Moderate Depreciation Risk"
    else:
        property_risk = "Stable Property Value"

    # Authority
    authority = "Municipal Corporation"

    # Suggestion logic
    if risk == "High":
        suggestion = "Immediate heat mitigation & large-scale tree plantation"
    elif risk == "Medium":
        suggestion = "Increase vegetation & apply reflective coating"
    else:
        suggestion = "Maintain greenery"

    # Store case
    cases.append({
        "image": filename,
        "location": location,
        "areatype": areatype,
        "lat": lat,
        "lon": lon,
        "risk": risk,
        "edge_percent": edge_percent,
        "green_percent": green_percent,
        "building_congestion": building_congestion,
        "uhvi_score": uhvi_score,
        "temp_rise": temp_rise,
        "property_risk": property_risk,
        "authority": authority,
        "suggestion": suggestion
    })

    generate_map()

    return render_template("dashboard.html", cases=cases, message="Heat Risk Analyzed Successfully!")


# ---------------- GENERATE MAP (Folium) ----------------
def generate_map():

    if not cases:
        m = folium.Map(location=[20.5937, 78.9629], zoom_start=5)
    else:
        last = cases[-1]
        m = folium.Map(location=[last["lat"], last["lon"]], zoom_start=12)

    heat_data = []

    for c in cases:

        heat_data.append([c["lat"], c["lon"], c["uhvi_score"]])

        # Marker color
        if c["risk"] == "High":
            color = "red"
        elif c["risk"] == "Medium":
            color = "orange"
        else:
            color = "green"

        # Popup
        popup_html = f"""
        <b>Heat Risk:</b> {c['risk']}<br>
        <b>UHVI:</b> {c['uhvi_score']}<br>
        <b>Green %:</b> {c['green_percent']}<br>
        <b>Surface %:</b> {c['edge_percent']}<br>
        <b>Building Congestion:</b> {c['building_congestion']}<br>
        <b>Temp Rise:</b> {c['temp_rise']}°C<br>
        """

        folium.CircleMarker(
            location=[c["lat"], c["lon"]],
            radius=10,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=popup_html
        ).add_to(m)

    # Add heatmap layer
    if heat_data:
        HeatMap(
            heat_data,
            min_opacity=0.3,
            max_zoom=18,
            radius=35,
            blur=20,
            gradient={0.2: "blue", 0.4: "lime", 0.6: "orange", 0.8: "red"}
        ).add_to(m)

    m.save("templates/map.html")


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)