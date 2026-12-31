from flask import Flask, jsonify, request
from flask_cors import CORS
import mariadb
import time
import json
import os
app = Flask(__name__)
vendorJSON = None
CORS(app)
dbConf = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "skap",
    "database": "Scanned"
}
# ** -> host="127.0.0.1", port="5000"
def dbConn():
    return mariadb.connect(**dbConf)

def resolveVendor(macAddr):
    vendor = "No vendor found"
    match = [entry["vendorName"] for entry in vendorJSON if entry.get("macPrefix").lower()==macAddr[:8].lower()]
    if match:
        vendor = match[0]
    
    return vendor

@app.route("/")
def home():
    return "Are you lost?"

@app.route("/api/update", methods=["POST"])
def updateEntry():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing info"}), 400
    
    try:
        # Not the best code, but gets the job done.
        conn = dbConn()
        queries = conn.cursor()
        apID = None # Have to declare APID in this scope because if theres a probe, I have to increment AP count. Theres probably a better way to do this tho.
        if "AP" in data:
            # Handle hidden entries with separate logic since we have to go off of BSSID instead of network name (SSID)
            if data["AP"]["SSID"] == "--Hidden--":
                if "BSSID" in data["AP"]: # If we know MAC of this hidden network
                    # If new entry, get a name for it
                    queries.execute("SELECT * FROM APS WHERE BSSID = ?", (data["AP"]["BSSID"],))
                    AP = queries.fetchall()
                    if not "HOST" in data: # Beacon frame
                        print("Beacon hidden", flush=True)
                        if AP: # Update RSSI, vendor, and timestamp
                            vendor = resolveVendor(data["AP"]["BSSID"])
                            queries.execute("UPDATE APS SET RSSI = ?, VENDOR = ?, TIMESTAMP = ? WHERE BSSID = ?", (data["AP"]["RSSI"], vendor, time.time(), data["AP"]["BSSID"]))

                        else: # New new AP entry
                            print("NEW Beacon hidden", flush=True)
                            # Fetch how many hidden networks already existWhat tx power would one need to jam wifi
                            queries.execute("SELECT COUNT(*) FROM APS WHERE SSID LIKE '--Hidden %'")
                            count = queries.fetchone()
                            name = count and f"--Hidden {int(count[0])+1}--" or "--Hidden 1--"
                            print(f"New hidden network {name}", flush=True)

                            queries.execute("INSERT INTO APS (BSSID, SSID, COMMENT, COUNT, HOSTS, TIMESTAMP, FIRSTSIG, RSSI) VALUES (?, ?, 'NONE', 0, 0, ?, ?, 0)", (data["AP"]["BSSID"], name, time.time(), time.time()))

                    else: # Probe 
                        print("Probe hidden", flush=True)
                        if AP: # Update RSSI, vendor, and timestamp
                            vendor = resolveVendor(data["AP"]["BSSID"])
                            queries.execute("UPDATE APS SET VENDOR = ?, TIMESTAMP = ? WHERE BSSID = ?", (vendor, time.time(), data["AP"]["BSSID"]))

                        else: # New new AP entry
                            # Fetch how many hidden networks already exist
                            queries.execute("SELECT COUNT(*) FROM APS WHERE SSID LIKE '--Hidden %'")
                            count = queries.fetchone()
                            name = count and f"--Hidden {int(count[0])+1}--" or "--Hidden 1--"
                            print(f"New hidden network {name}", flush=True)

                            queries.execute("INSERT INTO APS (BSSID, SSID, COMMENT, COUNT, HOSTS, TIMESTAMP, FIRSTSIG, RSSI) VALUES (?, ?, 'NONE', 0, 0, ?, ?, 0)", (data["AP"]["BSSID"], name, time.time(), time.time()))

                    queries.execute("SELECT ID FROM APS WHERE BSSID = ?", (data["AP"]["BSSID"],))
                    apID = int(queries.fetchone()[0])

                else: # If we don't know the MAC of the hidden network
                    print("Unknown hidden", flush=True)
                    queries.execute("SELECT * FROM APS WHERE SSID = '--Unknown Hiddens--'")
                    if not queries.fetchall():
                        queries.execute("INSERT INTO APS (SSID, COMMENT, COUNT, HOSTS, TIMESTAMP, FIRSTSIG, RSSI) VALUES ('--Unknown Hiddens--', 'NONE', 0, 0, ?, ?, 0)", (time.time(), time.time()))

                    queries.execute("SELECT ID FROM APS WHERE SSID = ?", (data["AP"]["SSID"],))
                    apID = int(queries.fetchone()[0])

            else:
                # Search for access points by SSID
                queries.execute("SELECT * FROM APS WHERE SSID = ?", (data["AP"]["SSID"],))
                AP = queries.fetchall()
                if not "HOST" in data: # If beacon frame
                    vendor = resolveVendor(data["AP"]["BSSID"])
                    if AP: # Update BSSID for AP entries that may not have one yet. Also updates RSSI
                        queries.execute("UPDATE APS SET BSSID = ?, RSSI = ?, VENDOR = ?, TIMESTAMP = ? WHERE SSID = ?", (data["AP"]["BSSID"], data["AP"]["RSSI"], vendor, time.time(), data["AP"]["SSID"]))

                    else:
                        queries.execute("INSERT INTO APS (BSSID, SSID, RSSI, VENDOR, COMMENT, COUNT, HOSTS, TIMESTAMP, FIRSTSIG) VALUES (?, ?, ?, ?, 'NONE', 0, 0, ?, ?)", (data["AP"]["BSSID"], data["AP"]["SSID"], data["AP"]["RSSI"], vendor, time.time(), time.time()))

                else: # If this is an AP discovered via probe frame instead of beacon
                    if AP:
                        if "BSSID" in data["AP"]: # Update entry if there's an AP in the database with no BSSID and the probe exposes one
                            vendor = resolveVendor(data["AP"]["BSSID"])
                            queries.execute("UPDATE APS SET BSSID = ?, VENDOR = ?, TIMESTAMP = ? WHERE SSID = ?", (data["AP"]["BSSID"], vendor, time.time(), data["AP"]["SSID"]))

                    else:
                        if "BSSID" in data["AP"]:
                            queries.execute("INSERT INTO APS (BSSID, SSID, COMMENT, COUNT, HOSTS, TIMESTAMP, FIRSTSIG, RSSI) VALUES (?, 'NONE', 0, 0, ?, ?, 0)", (data["AP"]["BSSID"], data["AP"]["SSID"], time.time(), time.time()))
                            
                        else:
                            queries.execute("INSERT INTO APS (SSID, COMMENT, COUNT, HOSTS, TIMESTAMP, FIRSTSIG, RSSI) VALUES (?, 'NONE', 0, 0, ?, ?, 0)", (data["AP"]["SSID"], time.time(), time.time()))

                queries.execute("SELECT ID FROM APS WHERE SSID = ?", (data["AP"]["SSID"],))
                apID = int(queries.fetchone()[0])

        if "HOST" in data: # If probe frame
            vendor = resolveVendor(data["HOST"]["MAC"])
            # Search for hosts
            queries.execute("SELECT * FROM HOSTS WHERE MAC = ?", (data["HOST"]["MAC"],))
            HOST = queries.fetchall()
            if not HOST:
                queries.execute("INSERT INTO HOSTS (MAC, VENDOR, RSSI, COMMENT, COUNT, TIMESTAMP, FIRSTSIG) VALUES (?, ?, ?, 'NONE', 1, ?, ?)", (data["HOST"]["MAC"], vendor, data["HOST"]["RSSI"], time.time(), time.time()))

            queries.execute("SELECT ID FROM HOSTS WHERE MAC = ?", (data["HOST"]["MAC"],))
            hID = int(queries.fetchone()[0])
            # Search for links
            queries.execute("SELECT * FROM LINKS WHERE APID = ? AND HID = ?", (apID, hID))
            LINKS = queries.fetchall()
            if not LINKS:
                queries.execute("INSERT INTO LINKS (APID, HID, COUNT, TIMESTAMP) VALUES (?, ?, 0, ?)", (apID, hID, time.time()))
                queries.execute("UPDATE APS SET HOSTS = HOSTS + 1 WHERE ID = ?", (apID,))
  
            queries.execute("SELECT ID FROM LINKS WHERE APID = ? AND HID = ?", (apID, hID))
            linkID = int(queries.fetchone()[0])
            # Update counters
            queries.execute("UPDATE APS SET COUNT = COUNT + 1 WHERE ID = ?", (apID,)) # No error handling for if APID is still NULL
            queries.execute("UPDATE HOSTS SET COUNT = COUNT + 1 WHERE ID = ?", (hID,))
            queries.execute("UPDATE HOSTS SET RSSI = ? WHERE ID = ?", (data["HOST"]["RSSI"], hID))
            queries.execute("UPDATE HOSTS SET TIMESTAMP = ? WHERE ID = ?", (time.time(), hID))
            queries.execute("UPDATE LINKS SET COUNT = COUNT + 1 WHERE ID = ?", (linkID,))
            queries.execute("UPDATE LINKS SET TIMESTAMP = ? WHERE ID = ?", (time.time(), linkID))

        if "BT" in data:
            # ID, MAC, COMPANY, LOCALNAME, RSSI, TIMESTAMP, FIRSTSIG, VENDOR 
            vendor = resolveVendor(data["BT"]["addr"])
            queries.execute("SELECT * FROM BTS WHERE MAC = ?", (data["BT"]["addr"],))
            BT = queries.fetchall()
            if not BT:
                companyIdent = "company_identifier" in data["BT"] and data["BT"]["company_identifier"] or "No CID"
                localName = "local_name" in data["BT"] and data["BT"]["local_name"] or "No Local Name"
                queries.execute("INSERT INTO BTS (MAC, COMPANY, LOCALNAME, RSSI, TIMESTAMP, FIRSTSIG, VENDOR, COMMENT) VALUES (?, ?, ?, ?, ?, ?, ?, 'NONE')", (data["BT"]["addr"], companyIdent, localName, data["BT"]["rssi"], time.time(), time.time(), vendor))

            queries.execute("SELECT ID FROM BTS WHERE MAC = ?", (data["BT"]["addr"],))
            bID = int(queries.fetchone()[0])
            queries.execute("UPDATE BTS SET RSSI = ? WHERE ID = ?", (data["BT"]["rssi"], bID))
            queries.execute("UPDATE BTS SET TIMESTAMP = ? WHERE ID = ?", (time.time(), bID))

        conn.commit()
        queries.close()
        conn.close()
        return jsonify({"success":"Database updated"}), 200
    except mariadb.Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@app.route("/api/fetch", methods=["GET"])
def fetchall():
    arg = request.args.get("param", default="all")
    try:
        fullData = {}
        conn = dbConn()
        queries = conn.cursor()
        match arg:
            case "all":
                # Search for bluetooth
                queries.execute("SELECT * FROM BTS ORDER BY RSSI DESC")
                fullData["BTS"]=queries.fetchall()
                # Search for access points
                queries.execute("SELECT * FROM APS ORDER BY RSSI DESC")
                fullData["APS"]=queries.fetchall()
                # Search for hosts
                queries.execute("SELECT * FROM HOSTS ORDER BY RSSI DESC")
                fullData["HOSTS"]=queries.fetchall()
                # Search for links
                queries.execute("SELECT * FROM LINKS")
                fullData["LINKS"]=queries.fetchall()
            case "closest": 
                # Search for bluetooth w/ strongest signal
                queries.execute("SELECT * FROM BTS ORDER BY RSSI DESC")
                fullData["BTS"]=queries.fetchall()
                # Search for hosts w/ strongest signal
                queries.execute("SELECT * FROM HOSTS ORDER BY RSSI DESC")
                fullData["HOSTS"]=queries.fetchall()
                # Search for APs w/ strongest signal
                queries.execute("SELECT * FROM APS ORDER BY RSSI DESC")
                fullData["APS"]=queries.fetchall()
            case "recent": 
                # Search for bluetooth w/ latest timestamp 
                queries.execute("SELECT * FROM BTS ORDER BY TIMESTAMP DESC")
                fullData["BTS"]=queries.fetchall()
                # Search for hosts w/ latest timestamp 
                queries.execute("SELECT * FROM HOSTS ORDER BY TIMESTAMP DESC")
                fullData["HOSTS"]=queries.fetchall()
                # Search for APs w/ latest timestamp
                queries.execute("SELECT * FROM APS ORDER BY TIMESTAMP DESC")
                fullData["APS"]=queries.fetchall()
                # Search for LINKS w/ latest timestamp
                queries.execute("SELECT * FROM LINKS ORDER BY TIMESTAMP DESC")
                fullData["LINKS"]=queries.fetchall()
            
        queries.close()
        conn.close()
        return jsonify(fullData), 200 
    except mariadb.Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@app.route("/api/clear", methods=["GET"])
def clearDB():
    arg = request.args.get("param", default="all")
    try:
        fullData = {}
        conn = dbConn()
        queries = conn.cursor()
        queries.execute("SET FOREIGN_KEY_CHECKS = 0")
        match arg:
            case "all":
                queries.execute("TRUNCATE TABLE APS")
                queries.execute("TRUNCATE TABLE BTS")
                queries.execute("TRUNCATE TABLE HOSTS")
                queries.execute("TRUNCATE TABLE LINKS")
            case "wifi":
                queries.execute("TRUNCATE TABLE APS")
                queries.execute("TRUNCATE TABLE HOSTS")
                queries.execute("TRUNCATE TABLE LINKS")
            case "bt":
                queries.execute("TRUNCATE TABLE BTS")
                
        queries.execute("SET FOREIGN_KEY_CHECKS = 1")
        queries.close()
        conn.close()
        return jsonify(fullData), 200 
    except mariadb.Error as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

def initJSON():
    global vendorJSON
    #projPath = "/home/hope/Skipskap"
    projPath = os.getenv("PROJPATH")
    with open(f"{projPath}/Python/macDB.json", "r", encoding="utf-8") as jsonFile:
        vendorJSON = json.load(jsonFile)

if __name__ == "__main__":
    initJSON()
    app.run(debug=True)
