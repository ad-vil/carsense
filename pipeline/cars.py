"""The cars CarSense covers. Every pull script loops over this list."""

YEARS = range(2010, 2021)  # range() stops before the end, so this is 2010 to 2020

# (make, our model name): every name NHTSA files that car under.
# Names change from year to year, and complaints and recalls don't always use
# the same one. Most 2014 Camry complaints are under "CAMRY HV", and 2019 BMW
# recalls are under "330I". A lookup under the wrong name returns nothing, so
# we ask for every name.
#
# Left out on purpose because they are different cars: Accord Crosstour,
# Elantra GT and Touring, Corolla iM and Matrix, BMW M3, and the fully electric
# Focus and RAV4.
CARS = {
    ("HONDA", "CIVIC"): [
        "CIVIC", "CIVIC HYBRID", "CIVIC SI", "CIVIC CNG", "CIVIC HATCH",
        "CIVIC HATCHBACK", "CIVIC HATCH TYPE-R", "CIVIC TYPE R",
    ],
    ("HONDA", "ACCORD"): [
        "ACCORD", "ACCORD HYBRID", "ACCORD PLUG IN HYBRID", "ACCORD FHEV",
    ],
    ("HONDA", "CR-V"): ["CR-V", "CR-V HYBRID"],
    ("TOYOTA", "COROLLA"): ["COROLLA", "COROLLA HYBRID", "COROLLA HATCHBACK"],
    ("TOYOTA", "CAMRY"): ["CAMRY", "CAMRY HV", "CAMRY HYBRID"],
    ("TOYOTA", "RAV4"): ["RAV4", "RAV4 HYBRID"],
    ("FORD", "F-150"): ["F-150", "F-150 REGULAR CAB", "F-150 SUPERCAB"],
    ("FORD", "FOCUS"): ["FOCUS"],
    ("FORD", "ESCAPE"): ["ESCAPE", "ESCAPE HYBRID", "ESCAPE HEV", "ESCAPE PHEV"],
    # Plain "SILVERADO" holds many 1500 recalls, plus some for the bigger HD
    # trucks. The HD-only ones need to come out during cleaning.
    ("CHEVROLET", "SILVERADO 1500"): [
        "SILVERADO 1500", "SILVERADO 1500 CREW CAB", "SILVERADO",
    ],
    ("CHEVROLET", "MALIBU"): ["MALIBU", "MALIBU HYBRID", "MALIBU ECO"],
    ("NISSAN", "ALTIMA"): ["ALTIMA", "ALTIMA HYBRID", "ALTIMA HEV"],
    ("NISSAN", "ROGUE"): ["ROGUE", "ROGUE HYBRID"],
    ("JEEP", "WRANGLER"): ["WRANGLER"],
    ("JEEP", "GRAND CHEROKEE"): ["GRAND CHEROKEE"],
    ("HYUNDAI", "ELANTRA"): ["ELANTRA"],
    ("HYUNDAI", "SONATA"): [
        "SONATA", "SONATA HYBRID", "SONATA HEV",
        "SONATA PLUG-IN", "SONATA PLUG-IN HYBRID",
    ],
    ("BMW", "3 SERIES"): [
        "3 SERIES", "3-SERIES", "320I", "320XI", "323I", "325I",
        "328", "328I", "328I XDRIVE", "328XI", "328D", "328XD",
        "330I", "330E",
        "335", "335I", "335I XDRIVE", "335IS", "335XI", "335D",
        "340I", "340XI", "M340I",
    ],
}
