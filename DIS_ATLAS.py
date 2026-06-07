import os
import siren
from siren.SIREN_Controller import SIREN_Controller
from sphere import CreateSphereVolumeDistribution


# Number of events to inject
events_to_inject = int(1e5)

# Expeirment to run
experiment = "ATLAS"

# Define the controller
controller = SIREN_Controller(events_to_inject, experiment, seed=99)

# Particle to inject
primary_type = siren.dataclasses.Particle.ParticleType.NuMu
cross_section_model = "CSMSDISSplines"
xsfiledir = siren.utilities.get_cross_section_model_path(cross_section_model)

# Cross Section Model
target_type = siren.dataclasses.Particle.ParticleType.Nucleon
DIS_xs = siren.interactions.DISFromSpline(
    os.path.join(xsfiledir, "dsdxdy_nu_CC_iso.fits"),
    os.path.join(xsfiledir, "sigma_nu_CC_iso.fits"),
    [primary_type],
    [target_type], "m"
)
primary_xs = siren.interactions.InteractionCollection(primary_type, [DIS_xs])
controller.SetInteractions(primary_xs)

# Primary distributions
primary_injection_distributions = {}
primary_physical_distributions = {}

# Energy distribution
# Power law
alpha, emin, emax = 1, 1e1, 1e3
edist = siren.distributions.PowerLaw(alpha, emin, emax)
# HE SN flux
# flux_file = siren.utilities.get_tabulated_flux_file("HE_SN","numu")
# edist = siren.distributions.TabulatedFluxDistribution(100, 1e6, flux_file, True) #bool is whether flux is physical
primary_injection_distributions["energy"] = edist
primary_physical_distributions["energy"] = edist

# Direction distribution
# injection_dir = siren.math.Vector3D(0, 0, 1)
# injection_dir.normalize()
# direction_distribution = siren.distributions.FixedDirection(injection_dir)
direction_distribution = siren.distributions.IsotropicDirection()
primary_injection_distributions["direction"] = direction_distribution
primary_physical_distributions["direction"] = direction_distribution

# Position distribution
position_distribution = controller.GetCylinderVolumePositionDistributionFromSector("tilecal")
# position_distribution = CreateSphereVolumeDistribution(
#     center=[0, 0, 0],   # Sphere center coordinates
#     radius=5.0          # Sphere radius in meters
# )
primary_injection_distributions["position"] = position_distribution

# Run the SIREN Controller
controller.SetProcesses(primary_type, primary_injection_distributions, primary_physical_distributions)
controller.Initialize()
events = controller.GenerateEvents()

# Save the output
os.makedirs("output", exist_ok=True)
controller.SaveEvents("output/NuMu_equal2", hdf5=False, siren_events=False)
