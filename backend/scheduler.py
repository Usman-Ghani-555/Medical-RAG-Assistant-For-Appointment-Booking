import datetime

def next_available_slot(doctor):
    """Return next available slot as a formatted datetime string.
    Extracts start time from time range (e.g., '10:00-14:00' -> '10:00')
    """
    today = datetime.date.today()
    
    # Extract start time from time range (e.g., '10:00-14:00' -> '10:00')
    time_range = doctor['time']
    start_time = time_range.split('-')[0]  # Get '10:00' from '10:00-14:00'
    
    for i in range(7):
        day = today + datetime.timedelta(days=i)
        if day.strftime("%A") in doctor["days"]:
            return f"{day} {start_time}"

    return "No slot available"
