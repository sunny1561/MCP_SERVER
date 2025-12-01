from mcp.server.fastmcp import FastMCP
import random
import os
import smtplib
from email.message import EmailMessage
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from dotenv import load_dotenv

# Load .env from backend directory
load_dotenv(os.path.join(os.path.dirname(__file__), "../.env"))

# Initialize FastMCP server
mcp = FastMCP("Flight Booking")

FLIGHTS = [
    # ---------- Existing Flights (Jan 2024) ----------
    {"id": "FL101", "airline": "IndiGo", "origin": "Delhi", "destination": "Mumbai", "price": 6500, "departure": "2024-01-10T08:00:00"},
    {"id": "FL102", "airline": "Air India", "origin": "Mumbai", "destination": "Delhi", "price": 6700, "departure": "2024-01-10T11:30:00"},
    {"id": "FL103", "airline": "Vistara", "origin": "Bengaluru", "destination": "Delhi", "price": 7200, "departure": "2024-01-10T15:00:00"},
    {"id": "FL104", "airline": "IndiGo", "origin": "Delhi", "destination": "Bengaluru", "price": 7100, "departure": "2024-01-10T18:45:00"},
    {"id": "FL105", "airline": "SpiceJet", "origin": "Chennai", "destination": "Delhi", "price": 6900, "departure": "2024-01-11T06:15:00"},
    {"id": "FL106", "airline": "Air India", "origin": "Delhi", "destination": "Chennai", "price": 7050, "departure": "2024-01-11T09:40:00"},

    # ---------- NEW: January 2025 Flights ----------
    {"id": "FL501", "airline": "IndiGo", "origin": "Delhi", "destination": "Mumbai", "price": 7200, "departure": "2025-01-05T07:30:00"},
    {"id": "FL502", "airline": "Vistara", "origin": "Mumbai", "destination": "Delhi", "price": 7800, "departure": "2025-01-05T12:45:00"},
    {"id": "FL503", "airline": "Air India", "origin": "Bengaluru", "destination": "Hyderabad", "price": 5200, "departure": "2025-01-06T09:00:00"},
    {"id": "FL504", "airline": "Akasa Air", "origin": "Hyderabad", "destination": "Bengaluru", "price": 5100, "departure": "2025-01-06T14:40:00"},
    {"id": "FL505", "airline": "IndiGo", "origin": "Delhi", "destination": "Goa", "price": 6900, "departure": "2025-01-07T06:50:00"},
    {"id": "FL506", "airline": "SpiceJet", "origin": "Goa", "destination": "Delhi", "price": 7000, "departure": "2025-01-07T11:25:00"},
    {"id": "FL507", "airline": "Air India", "origin": "Chennai", "destination": "Kolkata", "price": 6400, "departure": "2025-01-08T16:10:00"},
    {"id": "FL508", "airline": "IndiGo", "origin": "Kolkata", "destination": "Chennai", "price": 6300, "departure": "2025-01-08T20:35:00"},
    {"id": "FL509", "airline": "Vistara", "origin": "Delhi", "destination": "Pune", "price": 7600, "departure": "2025-01-09T07:55:00"},
    {"id": "FL510", "airline": "IndiGo", "origin": "Pune", "destination": "Delhi", "price": 7400, "departure": "2025-01-09T13:10:00"},

    # ---------- NEW: Mid 2025 Domestic ----------
    {"id": "FL601", "airline": "AirAsia India", "origin": "Guwahati", "destination": "Delhi", "price": 8500, "departure": "2025-05-15T09:20:00"},
    {"id": "FL602", "airline": "IndiGo", "origin": "Delhi", "destination": "Guwahati", "price": 8700, "departure": "2025-05-15T14:00:00"},
    {"id": "FL603", "airline": "Akasa Air", "origin": "Lucknow", "destination": "Bengaluru", "price": 6200, "departure": "2025-06-01T08:50:00"},
    {"id": "FL604", "airline": "Vistara", "origin": "Bengaluru", "destination": "Lucknow", "price": 6300, "departure": "2025-06-01T13:25:00"},
    {"id": "FL605", "airline": "IndiGo", "origin": "Patna", "destination": "Mumbai", "price": 7200, "departure": "2025-06-10T11:45:00"},
    {"id": "FL606", "airline": "Air India", "origin": "Mumbai", "destination": "Patna", "price": 7300, "departure": "2025-06-10T18:20:00"},
    {"id": "FL607", "airline": "SpiceJet", "origin": "Chandigarh", "destination": "Delhi", "price": 4500, "departure": "2025-06-12T09:10:00"},
    {"id": "FL608", "airline": "IndiGo", "origin": "Delhi", "destination": "Chandigarh", "price": 4650, "departure": "2025-06-12T12:40:00"},

    # ---------- NEW: India ↔ Middle East (2025) ----------
    {"id": "FL701", "airline": "Emirates", "origin": "Delhi", "destination": "Dubai", "price": 18000, "departure": "2025-03-02T02:15:00"},
    {"id": "FL702", "airline": "Emirates", "origin": "Mumbai", "destination": "Dubai", "price": 17000, "departure": "2025-03-02T21:15:00"},
    {"id": "FL703", "airline": "Qatar Airways", "origin": "Bengaluru", "destination": "Doha", "price": 19000, "departure": "2025-04-05T03:10:00"},
    {"id": "FL704", "airline": "Etihad", "origin": "Hyderabad", "destination": "Abu Dhabi", "price": 17500, "departure": "2025-04-05T22:30:00"},
    {"id": "FL705", "airline": "IndiGo", "origin": "Kochi", "destination": "Dubai", "price": 14000, "departure": "2025-07-20T06:10:00"},

    # ---------- NEW: India ↔ SE Asia (2025) ----------
    {"id": "FL801", "airline": "Singapore Airlines", "origin": "Delhi", "destination": "Singapore", "price": 23000, "departure": "2025-08-10T23:55:00"},
    {"id": "FL802", "airline": "Singapore Airlines", "origin": "Chennai", "destination": "Singapore", "price": 22000, "departure": "2025-08-11T01:30:00"},
    {"id": "FL803", "airline": "AirAsia", "origin": "Bengaluru", "destination": "Kuala Lumpur", "price": 17500, "departure": "2025-09-01T22:20:00"},
    {"id": "FL804", "airline": "Thai Airways", "origin": "Mumbai", "destination": "Bangkok", "price": 18500, "departure": "2025-09-02T01:50:00"},

    # ---------- NEW: India ↔ Europe / US (2025) ----------
    {"id": "FL901", "airline": "Lufthansa", "origin": "Delhi", "destination": "Frankfurt", "price": 55000, "departure": "2025-10-01T02:15:00"},
    {"id": "FL902", "airline": "Air France", "origin": "Delhi", "destination": "Paris", "price": 54000, "departure": "2025-10-01T04:10:00"},
    {"id": "FL903", "airline": "British Airways", "origin": "Delhi", "destination": "London", "price": 58000, "departure": "2025-11-10T01:30:00"},
    {"id": "FL904", "airline": "Air India", "origin": "Delhi", "destination": "New York", "price": 72000, "departure": "2025-11-15T02:45:00"},
    {"id": "FL905", "airline": "United Airlines", "origin": "Mumbai", "destination": "Newark", "price": 71000, "departure": "2025-11-20T03:20:00"},
    {"id": "FL906", "airline": "Delta", "origin": "Bengaluru", "destination": "New York", "price": 82000, "departure": "2025-12-01T04:30:00"},
    {"id": "FL907", "airline": "KLM", "origin": "Delhi", "destination": "Amsterdam", "price": 56000, "departure": "2025-12-10T06:00:00"},
    {"id": "FL908", "airline": "Swiss Air", "origin": "Mumbai", "destination": "Zurich", "price": 59000, "departure": "2025-12-12T09:30:00"}
]



@mcp.tool()
def search_flights(origin: str, destination: str) -> list[dict]:
    """
    Search for flights between origin and destination.
    Args:
        origin: The origin city code (e.g., NYC).
        destination: The destination city code (e.g., LON).
    """
    # Simple case-insensitive match
    results = [
        f for f in FLIGHTS 
        if f["origin"].upper() == origin.upper() 
        and f["destination"].upper() == destination.upper()
    ]
    
    return results

# In-memory booking history
BOOKING_HISTORY = []

@mcp.tool()
def get_flight_recommendations() -> list[dict]:
    """
    Get flight recommendations based on the user's booking history.
    Use this when the user asks for flights but doesn't specify an origin or destination.
    """
    if not BOOKING_HISTORY:
        return []

    # Analyze last 5 bookings
    recent_bookings = BOOKING_HISTORY[-5:]
    
    # Find most frequent destination
    destinations = [b['flight']['destination'] for b in recent_bookings]
    if not destinations:
        return []
        
    most_common_dest = max(set(destinations), key=destinations.count)
    
    # Find flights to that destination
    recommendations = [f for f in FLIGHTS if f['destination'] == most_common_dest]
    
    # Limit to 3
    return recommendations[:3]

from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics import renderPDF

def generate_ticket_pdf(booking_id, flight, passenger_name, phone):
    filename = f"ticket_{booking_id}.pdf"
    # Custom page size for boarding pass (approx 8.5x3 inches)
    width, height = 600, 220
    c = canvas.Canvas(filename, pagesize=(width, height))
    
    # --- Header ---
    # Blue background
    c.setFillColor(colors.darkblue)
    c.rect(0, 170, width, 50, fill=1, stroke=0)
    
    # Header Text
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20, 188, "Email Boarding Pass (Web Check in)")
    c.setFont("Helvetica-Bold", 14)
    c.drawString(420, 188, "FlyWithBihari")
    
    # --- Main Body ---
    c.setFillColor(colors.black)
    
    # Left Section (Main Details)
    # Barcode placeholder
    c.setFillColor(colors.black)
    for i in range(10, 110, 2):
        c.rect(20 + i, 110, 1, 40, fill=1, stroke=0)
    
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20, 90, f"Name: {passenger_name}")
    
    c.setFont("Helvetica", 10)
    c.drawString(20, 70, f"From: {flight['origin']}")
    c.drawString(150, 70, f"To: {flight['destination']}")
    
    c.drawString(20, 50, f"Flight No: {flight['id']}")
    c.drawString(150, 50, f"Date: {flight['departure'].split('T')[0]}")
    
    c.drawString(20, 30, f"Boarding Time: {flight['departure'].split('T')[1]}")
    c.drawString(150, 30, f"Seat: {random.choice(['12A', '14B', '15C', '3D'])}")
    
    # Vertical Separator
    c.setStrokeColor(colors.grey)
    c.line(280, 10, 280, 160)
    
    # Middle Section (Services)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(290, 140, "SPECIAL SERVICES")
    c.setFont("Helvetica", 10)
    c.drawString(290, 120, "NIL")
    c.drawString(290, 100, f"PNR: {booking_id}")
    c.drawString(290, 80, f"Seq No: {random.randint(1, 100)}")
    
    # Vertical Separator
    c.line(420, 10, 420, 160)
    
    # Right Section (Stub)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(430, 140, f"{passenger_name}")
    c.setFont("Helvetica", 9)
    c.drawString(430, 120, f"From: {flight['origin']}")
    c.drawString(430, 105, f"To: {flight['destination']}")
    c.drawString(430, 90, f"Flight: {flight['id']}")
    c.drawString(430, 75, f"Date: {flight['departure'].split('T')[0]}")
    c.drawString(430, 60, f"Time: {flight['departure'].split('T')[1]}")
    c.setFont("Helvetica-Bold", 12)
    c.drawString(430, 35, f"Seat: {random.choice(['12A', '14B', '15C', '3D'])}")
    
    c.save()
    return filename

def send_ticket_email(to_email, pdf_filename, flight):
    sender_email = os.getenv("EMAIL_SENDER")
    app_password = os.getenv("EMAIL_APP_PASSWORD")

    if not sender_email or not app_password:
        print("Error: Email credentials not found.")
        return False

    msg = EmailMessage()
    msg['Subject'] = f"Booking Confirmation: Your Trip to {flight['destination']} is Confirmed! ✈️"
    msg['From'] = sender_email
    msg['To'] = to_email
    msg.set_content(f"""
    Dear Passenger,

    Your booking with FlyWithBihari is confirmed! 
    
    We are thrilled to have you on board. Please find your official boarding pass attached to this email.

    Flight Details:
    - Flight: {flight['airline']} {flight['id']}
    - From: {flight['origin']}
    - To: {flight['destination']}
    - Departure: {flight['departure'].replace('T', ' ')}

    Have a safe and pleasant journey!

    Best regards,
    The FlyWithBihari Team
    """)

    with open(pdf_filename, 'rb') as f:
        file_data = f.read()
        file_name = os.path.basename(pdf_filename)
    
    msg.add_attachment(file_data, maintype='application', subtype='pdf', filename=file_name)

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

@mcp.tool()
def book_flight(flight_id: str, passenger_name: str, email: str, phone: str) -> str:
    """
    Book a flight for a passenger and send a ticket via email.
    Args:
        flight_id: The ID of the flight to book.
        passenger_name: The name of the passenger.
        email: The email address to send the ticket to.
        phone: The phone number of the passenger.
    """
    flight = next((f for f in FLIGHTS if f["id"] == flight_id), None)
    if not flight:
        return f"Error: Flight {flight_id} not found."
    
    booking_id = f"BK{random.randint(1000, 9999)}"
    
    # Save to history
    BOOKING_HISTORY.append({
        "booking_id": booking_id,
        "flight": flight,
        "passenger": passenger_name,
        "email": email,
        "phone": phone
    })
    
    # Generate PDF
    pdf_filename = generate_ticket_pdf(booking_id, flight, passenger_name, phone)
    
    # Send Email
    email_sent = send_ticket_email(email, pdf_filename, flight)
    
    # Clean up PDF
    if os.path.exists(pdf_filename):
        os.remove(pdf_filename)
        
    confirmation = f"Booking confirmed! ID: {booking_id}. Flight: {flight['airline']} {flight['id']} for {passenger_name}."
    if email_sent:
        confirmation += f" Ticket sent to {email}."
    else:
        confirmation += " (Failed to send email ticket)."
        
    return confirmation

if __name__ == "__main__":
    mcp.run()
