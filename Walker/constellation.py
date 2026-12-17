class Satellite(object):
    def __init__(self,
                 name,
                 altitude,
                 eccentricity,
                 inclination,
                 right_ascension,
                 perigee,
                 ta,
                 beam,
                 focus='earth',
                 rads=True):
        self._name = name
        self._altitude = altitude
        self.eccentricity = eccentricity
        self._focus = focus
        self._true_alt = self._altitude + self.__get_radius()
        self._beam = beam

        if rads:
            self.inclination_r = inclination
            self.right_ascension_r = right_ascension
            self.perigee_r = perigee
            self.ta_r = ta
            self.inclination, self.right_ascension, self.perigee, self.ta = self.__convert_to_degs()
        else:
            #TODO
            pass

class Constellation:

    def __init__(
            self,
            number_satellites,
            orbital_period,
            altitude,
            beam_width,
            eccentricity,
            inclination,
            name,
            focus ='earth'       
    ):
        self.number_satellites = number_satellites
        self.orbital_period = orbital_period
        self.altitude = altitude
        self.beam_width = beam_width
        self.eccentricity = eccentricity
        self.inclination = inclination
        self.name = name
        self.focus = focus
        self.satellites = []

class Walker(Constellation):
    def __init__(self, 
                 number_satellites, 
                 number_planes,
                 phasing,
                 inclination,
                 altitude, 
                 eccentricity,
                 beam_width,
                 constellation_name,
                 focus = "earth",
                 starting_number = 0):
        self.number_satellites = number_satellites
        self.number_planes = number_planes
        self.phasing = phasing
        self.inclination = inclination
        self.altitude = altitude
        self.eccentricity = eccentricity
        self.beam_width = beam_width
        self.focus = focus
        self.starting_number = starting_number
        self.constellation_name = constellation_name
        ##
        self.satellites_per_plane, self.corrected_phasing = self.__calculate_sats_per_plane()
        self.perigee_positions = self.__perigee_positions()
        self.raan = self.__calculate_raan()
        self.ta = self.__calculate_ta()

    def __calculate_sats_per_plane(self):
        satellites_per_plane = int(self.number_satellites/self.number_planes)
        corrected_phasing = 360*self.phasing/self.number_satellites,
        return satellites_per_plane, corrected_phasing

    def __perigee_positions(self):
        perigees = list(range(0, 360, int(self.satellites_per_plane)))
        all_perigees = []
        for _ in range(self.number_planes):
            print(perigees)
            all_perigees.extend(perigees)
        return all_perigees
    
    def __calculate_raan(self):
        raan = [0]*self.number_satellites
        for i in range(self.satellites_per_plane, self.number_satellites):
            raan[i] = raan[i-self.satellites_per_plane]+360/self.number_planes
        return raan
    
    def __calculate_ta(self):
        ta = [0]*self.number_satellites
        for i in range(self.satellites_per_plane, self.number_satellites):
            ta[i] = ta[i-self.satellites_per_plane]+self.corrected_phasing
        return ta
    
    def __build_satellites(self):
        satellites = []
        for i in range(self.number_satellites):
            sat_num = i + self.starting_number+1
            sat_name = self.constellation_name+' '+str(sat_num)
            satellites.append(Satellite(sat_name, self.altitude, self.eccentricity, self.inclination, self.raan[i],
                                        self.perigee_positions[i], self.ta[i], self.beam_width, focus=self.focus,
                                        rads=True))
        return satellites
    
# test = Walker(10,2,100,50,1000,30,10)
# print(test.perigee_positions)




        