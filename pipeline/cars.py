"""The cars CarSense covers. Every pull script loops over this list."""

YEARS = range(2010, 2021)  # range() stops before the end, so this is 2010 to 2020

# (make, our model name): every name NHTSA files that car under.
# Names change from year to year. Most 2014 Camry complaints are under
# "CAMRY HV", for example. A lookup under the wrong name returns nothing, so we
# ask for every name. Different cars with a shared name, such as the Accord
# Crosstour and Elantra GT, are left out on purpose.
CARS = {
    ("HONDA", "CIVIC"): ["CIVIC", "CIVIC HYBRID", "CIVIC SI", "CIVIC HATCH", "CIVIC HATCH TYPE-R"],
    ("HONDA", "ACCORD"): ["ACCORD", "ACCORD HYBRID", "ACCORD PLUG IN HYBRID"],
    ("HONDA", "CR-V"): ["CR-V"],
    ("TOYOTA", "COROLLA"): ["COROLLA", "COROLLA HYBRID"],
    ("TOYOTA", "CAMRY"): ["CAMRY", "CAMRY HV", "CAMRY HYBRID"],
    ("TOYOTA", "RAV4"): ["RAV4", "RAV4 HYBRID"],
    ("FORD", "F-150"): ["F-150", "F-150 REGULAR CAB", "F-150 SUPERCAB"],
    ("FORD", "FOCUS"): ["FOCUS"],
    ("FORD", "ESCAPE"): ["ESCAPE", "ESCAPE HEV", "ESCAPE PHEV"],
    ("CHEVROLET", "SILVERADO 1500"): ["SILVERADO 1500", "SILVERADO 1500 CREW CAB"],
    ("CHEVROLET", "MALIBU"): ["MALIBU", "MALIBU HYBRID"],
    ("NISSAN", "ALTIMA"): ["ALTIMA", "ALTIMA HYBRID", "ALTIMA HEV"],
    ("NISSAN", "ROGUE"): ["ROGUE"],
    ("JEEP", "WRANGLER"): ["WRANGLER"],
    ("JEEP", "GRAND CHEROKEE"): ["GRAND CHEROKEE"],
    ("HYUNDAI", "ELANTRA"): ["ELANTRA"],
    ("HYUNDAI", "SONATA"): ["SONATA", "SONATA HYBRID", "SONATA PLUG-IN"],
    ("BMW", "3 SERIES"): [
        "3 SERIES", "320I", "320XI", "323I", "325I",
        "328I", "328I XDRIVE", "328XI", "328D", "328XD",
        "335I", "335I XDRIVE", "335IS", "335XI",
    ],
}
