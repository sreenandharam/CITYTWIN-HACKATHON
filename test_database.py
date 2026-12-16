from database.database import (
    initialize_database,
    add_intervention,
    get_interventions,
    delete_intervention
)
# Initialize database
initialize_database()

# Add a tree plantation site
site_id = add_intervention(
    "Tree Plantation",
    12.974784,
    77.588882
)

print("Location saved successfully!")
print("Saved ID:", site_id)

# Retrieve all locations
locations = get_interventions()

print("\nSaved Locations:")

for location in locations:
    print(location)

# Delete the test location
deleted = delete_intervention(site_id)

print("\nTest location deleted:", deleted)

# Check database again
print("Remaining records:", len(get_interventions()))
