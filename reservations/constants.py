"""
Centralized constants for the reservations app.
"""
from datetime import time

# Operating hours
OPENING_TIME = time(9, 0)
CLOSING_TIME = time(20, 0)

# Slot configuration
SLOT_DURATION_MINUTES = 30

# Duration choices for reservations (in hours)
DURATION_CHOICES = [
    (0.5, '30 minut'),
    (1.0, '1 hodina'),
    (1.5, '1,5 hodiny'),
    (2.0, '2 hodiny'),
]
