from flask import Blueprint, request, jsonify
import asyncio
from services.events_service import search_and_extract

events_bp = Blueprint("events", __name__)

@events_bp.route("/events", methods=["GET"]) 
def get_events():
    speaker = request.args.get("speaker")
    print(f"[CONTROLLER] Received request for speaker: {speaker}")
    
    if not speaker:
        return jsonify({"error": "speaker query parameter is required"}), 400

    # Run the async orchestrator
    try:
        print(f"[CONTROLLER] Starting async search...")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(search_and_extract(speaker))
        loop.close()
        print(f"[CONTROLLER] Search completed, returning result")
        return jsonify(result), 200
    except Exception as e:
        print(f"[CONTROLLER] Error: {str(e)}")
        return jsonify({"error": "internal", "details": str(e)}), 500