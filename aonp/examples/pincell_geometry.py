"""
Simple pincell geometry for AONP example.

This script defines a UO2 fuel pin surrounded by water moderator.
It must define a 'geometry' variable that will be exported.
"""

import openmc

# Get materials from context (passed by runner)
# materials dictionary should contain 'fuel' and 'water'
fuel = next((m for m in materials if m.name == "UO2 Fuel"), None)
water = next((m for m in materials if m.name == "Light Water"), None)

if fuel is None:
    raise ValueError(f"Could not find 'UO2 Fuel' material. Available: {[m.name for m in materials]}")
if water is None:
    raise ValueError(f"Could not find 'Light Water' material. Available: {[m.name for m in materials]}")

# Define surfaces
fuel_radius = openmc.ZCylinder(r=0.39)  # cm
pitch = 1.26  # cm (pincell pitch)
x_min = openmc.XPlane(-pitch/2, boundary_type='reflective')
x_max = openmc.XPlane(+pitch/2, boundary_type='reflective')
y_min = openmc.YPlane(-pitch/2, boundary_type='reflective')
y_max = openmc.YPlane(+pitch/2, boundary_type='reflective')
z_min = openmc.ZPlane(-1.0, boundary_type='reflective')
z_max = openmc.ZPlane(+1.0, boundary_type='reflective')

# Create cells - fuel must also be bounded by z planes
fuel_region = (-fuel_radius & +z_min & -z_max)
fuel_cell = openmc.Cell(fill=fuel, region=fuel_region)
moderator_region = (+fuel_radius & +x_min & -x_max & +y_min & -y_max & +z_min & -z_max)
water_cell = openmc.Cell(fill=water, region=moderator_region)

# Create universe
root_universe = openmc.Universe(cells=[fuel_cell, water_cell])

# Create geometry
geometry = openmc.Geometry(root_universe)

