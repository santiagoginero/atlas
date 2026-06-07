from siren import geometry, detector, distributions, math as sirenMath
import math

class SphereVolumePositionDistribution(distributions.VertexPositionDistribution):
    def __init__(self, sphere):
        distributions.VertexPositionDistribution.__init__(self)
        self.sphere = sphere
        
    def SamplePosition(self, rand, detectorModel, interactions, record):
        radius = self.sphere.GetRadius()
        
        # Sample uniformly within spherical volume
        r = math.pow(rand.Uniform(0, radius**3), 1.0/3.0)
        
        # Sample isotropic direction for position within sphere
        cosTheta = rand.Uniform(-1.0, 1.0)
        sinTheta = math.sqrt(1.0 - cosTheta*cosTheta)
        phi = rand.Uniform(0, 2 * math.pi)
        
        # Convert to Cartesian coordinates
        pos = sirenMath.Vector3D(
            r * sinTheta * math.cos(phi),
            r * sinTheta * math.sin(phi), 
            r * cosTheta
        )
        
        finalPos = self.sphere.LocalToGlobalPosition(pos)
        dir = record.GetDirection()
        
        # Find intersections with sphere
        intersections = self.sphere.Intersections(finalPos, dir)
        detectorModel.SortIntersections(intersections)
        
        if len(intersections) == 0:
            initPos = finalPos
        elif len(intersections) >= 2:
            initPos = intersections[0].position
        else:
            raise RuntimeError("Only found one sphere intersection!")
        
        return (initPos, finalPos)
    
    def GenerationProbability(self, detectorModel, interactions, record):
        radius = self.sphere.GetRadius()
        pos = self.sphere.GlobalToLocalPosition(record.interaction_vertex)
        r = math.sqrt(pos.GetX()**2 + pos.GetY()**2 + pos.GetZ()**2)
        
        if r >= radius:
            return 0.0
        else:
            volume = (4.0/3.0) * math.pi * (radius**3)
            return 1.0 / volume
    
    def InjectionBounds(self, detectorModel, interactions, interaction):
        dir = sirenMath.Vector3D(interaction.primary_momentum[1], 
                                interaction.primary_momentum[2], 
                                interaction.primary_momentum[3])
        dir.normalize()
        pos = sirenMath.Vector3D(interaction.interaction_vertex)
        
        intersections = self.sphere.Intersections(pos, dir)
        detectorModel.SortIntersections(intersections)
        
        if len(intersections) == 0:
            return (sirenMath.Vector3D(0, 0, 0), sirenMath.Vector3D(0, 0, 0))
        elif len(intersections) >= 2:
            return (intersections[0].position, intersections[-1].position)
        else:
            raise RuntimeError("Only found one sphere intersection!")
    
    def Name(self):
        return "SphereVolumePositionDistribution"
    
    def clone(self):
        return SphereVolumePositionDistribution(self.sphere)
    
    def equal(self, other):
        if not isinstance(other, SphereVolumePositionDistribution):
            return False
        return self.sphere == other.sphere
    
    def less(self, other):
        if not isinstance(other, SphereVolumePositionDistribution):
            return id(self) < id(other)
        return self.sphere < other.sphere
    
    def AreEquivalent(self, detectorModel, interactions, distribution, 
                     secondDetectorModel, secondInteractions):
        return self.equal(distribution)

def CreateSphereVolumeDistribution(center, radius):
    """
    Create a sphere volume position distribution
    
    Args:
        center: [x, y, z] coordinates of sphere center
        radius: radius of the sphere in meters
    """
    # Create Vector3D directly from center coordinates
    centerVec = sirenMath.Vector3D(center[0], center[1], center[2])
    placement = geometry.Placement(centerVec)
    
    # Create sphere (innerRadius=0 for solid sphere)
    sphere = geometry.Sphere(placement, radius, 0.0)
    
    return SphereVolumePositionDistribution(sphere)
