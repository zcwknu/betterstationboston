"""Station coordinates (MBTA GTFS export, 2023, via Hugging Face mirror) and line orderings."""
import math

S = {
 'Alewife':(42.39583,-71.141287),'Davis':(42.39674,-71.121815),'Porter':(42.3884,-71.119149),
 'Harvard':(42.373362,-71.118956),'Central':(42.365486,-71.103802),'Kendall/MIT':(42.362491,-71.086176),
 'Charles/MGH':(42.361166,-71.070628),'Park Street':(42.356395,-71.062424),'Downtown Crossing':(42.355518,-71.060225),
 'South Station':(42.352271,-71.055242),'Broadway':(42.342622,-71.056967),'Andrew':(42.330154,-71.057655),
 'JFK/UMass':(42.320685,-71.052391),'Savin Hill':(42.31129,-71.053331),'Fields Corner':(42.300093,-71.061667),
 'Shawmut':(42.293126,-71.065738),'Ashmont':(42.28452,-71.063777),'North Quincy':(42.275275,-71.029583),
 'Wollaston':(42.266514,-71.020337),'Quincy Center':(42.251809,-71.005409),'Quincy Adams':(42.233391,-71.007153),
 'Braintree':(42.207854,-71.001138),
 # Orange
 'Oak Grove':(42.43668,-71.071097),'Malden Center':(42.426632,-71.07411),'Wellington':(42.40237,-71.077082),
 'Assembly':(42.392811,-71.077257),'Sullivan Square':(42.383975,-71.076994),'Community College':(42.373622,-71.069533),
 'North Station':(42.365577,-71.06129),'Haymarket':(42.363021,-71.05829),'State':(42.358978,-71.057598),
 'Chinatown':(42.352547,-71.062752),'Tufts Medical Center':(42.349662,-71.063917),'Back Bay':(42.34735,-71.075727),
 'Massachusetts Avenue':(42.341512,-71.083423),'Ruggles':(42.336377,-71.088961),'Roxbury Crossing':(42.331397,-71.095451),
 'Jackson Square':(42.323132,-71.099592),'Stony Brook':(42.317062,-71.104248),'Green Street':(42.310525,-71.107414),
 'Forest Hills':(42.300713,-71.113943),
 # Green trunk + branches
 'Medford/Tufts':(42.407975,-71.117044),'Ball Square':(42.399889,-71.111003),'Magoun Square':(42.393682,-71.106388),
 'Gilman Square':(42.387928,-71.096766),'East Somerville':(42.379467,-71.086625),'Union Square':(42.377359,-71.094761),
 'Lechmere':(42.371572,-71.076584),'Science Park/West End':(42.366664,-71.067666),'Government Center':(42.359705,-71.059215),
 'Boylston':(42.35302,-71.06459),'Arlington':(42.351902,-71.070893),'Copley':(42.349974,-71.077447),
 'Hynes Convention Center':(42.347888,-71.087903),'Kenmore':(42.348949,-71.095169),
 'Blandford Street':(42.349293,-71.100258),'Boston University East':(42.349735,-71.103889),'Boston University Central':(42.350082,-71.106865),
 'Amory Street':(42.350992,-71.114748),'Babcock Street':(42.351616,-71.119924),"Packard's Corner":(42.351967,-71.125031),
 'Harvard Avenue':(42.350243,-71.131355),'Griggs Street':(42.348545,-71.134949),'Allston Street':(42.348701,-71.137955),
 'Warren Street':(42.348343,-71.140457),'Washington Street':(42.343864,-71.142853),'Sutherland Road':(42.341614,-71.146202),
 'Chiswick Road':(42.340805,-71.150711),'Chestnut Hill Avenue':(42.338169,-71.15316),'South Street':(42.3396,-71.157661),
 'Boston College':(42.340081,-71.166769),
 "Saint Mary's Street":(42.345974,-71.107353),'Hawes Street':(42.344906,-71.111145),'Kent Street':(42.344074,-71.114197),
 'Saint Paul Street':(42.343327,-71.116997),'Coolidge Corner':(42.342116,-71.121263),'Summit Avenue':(42.34111,-71.12561),
 'Brandon Hall':(42.340023,-71.129082),'Fairbanks Street':(42.339725,-71.131073),'Washington Square':(42.339394,-71.13533),
 'Tappan Street':(42.338459,-71.138702),'Dean Road':(42.337807,-71.141853),'Englewood Avenue':(42.336971,-71.14566),
 'Cleveland Circle':(42.336142,-71.149326),
 'Fenway':(42.345403,-71.104213),'Longwood':(42.341702,-71.109956),'Brookline Village':(42.332608,-71.116857),
 'Brookline Hills':(42.331316,-71.126683),'Beaconsfield':(42.335765,-71.140455),'Reservoir':(42.335088,-71.148758),
 'Chestnut Hill':(42.326753,-71.164699),'Newton Centre':(42.329443,-71.192414),'Newton Highlands':(42.322381,-71.205509),
 'Eliot':(42.319045,-71.216684),'Waban':(42.325845,-71.230609),'Woodland':(42.332902,-71.243362),'Riverside':(42.337352,-71.252685),
 'Prudential':(42.34557,-71.081696),'Symphony':(42.342687,-71.085056),'Northeastern University':(42.340401,-71.088806),
 'Museum of Fine Arts':(42.337711,-71.095512),'Longwood Medical Area':(42.33596,-71.100052),'Brigham Circle':(42.334229,-71.104609),
 'Fenwood Road':(42.333706,-71.105728),'Mission Park':(42.333195,-71.109756),'Riverway':(42.331684,-71.111931),
 'Back of the Hill':(42.330139,-71.111313),'Heath Street':(42.328316,-71.110252),
}

RED_TRUNK = ['Alewife','Davis','Porter','Harvard','Central','Kendall/MIT','Charles/MGH','Park Street','Downtown Crossing',
             'South Station','Broadway','Andrew','JFK/UMass']
LINES = {
 'Red (Ashmont)': RED_TRUNK + ['Savin Hill','Fields Corner','Shawmut','Ashmont'],
 'Red (Braintree)': RED_TRUNK + ['North Quincy','Wollaston','Quincy Center','Quincy Adams','Braintree'],
 'Orange': ['Oak Grove','Malden Center','Wellington','Assembly','Sullivan Square','Community College','North Station',
            'Haymarket','State','Downtown Crossing','Chinatown','Tufts Medical Center','Back Bay','Massachusetts Avenue',
            'Ruggles','Roxbury Crossing','Jackson Square','Stony Brook','Green Street','Forest Hills'],
}
GTRUNK_E = ['Medford/Tufts','Ball Square','Magoun Square','Gilman Square','East Somerville','Lechmere','Science Park/West End',
            'North Station','Haymarket','Government Center','Park Street','Boylston','Arlington','Copley']
GTRUNK_D = ['Union Square','Lechmere','Science Park/West End','North Station','Haymarket','Government Center','Park Street',
            'Boylston','Arlington','Copley','Hynes Convention Center','Kenmore']
GTRUNK_BC = ['Government Center','Park Street','Boylston','Arlington','Copley','Hynes Convention Center','Kenmore']
LINES['Green B'] = GTRUNK_BC + ['Blandford Street','Boston University East','Boston University Central','Amory Street','Babcock Street',
    "Packard's Corner",'Harvard Avenue','Griggs Street','Allston Street','Warren Street','Washington Street','Sutherland Road',
    'Chiswick Road','Chestnut Hill Avenue','South Street','Boston College']
LINES['Green C'] = GTRUNK_BC + ["Saint Mary's Street",'Hawes Street','Kent Street','Saint Paul Street','Coolidge Corner','Summit Avenue',
    'Brandon Hall','Fairbanks Street','Washington Square','Tappan Street','Dean Road','Englewood Avenue','Cleveland Circle']
LINES['Green D'] = GTRUNK_D + ['Fenway','Longwood','Brookline Village','Brookline Hills','Beaconsfield','Reservoir','Chestnut Hill',
    'Newton Centre','Newton Highlands','Eliot','Waban','Woodland','Riverside']
LINES['Green E'] = GTRUNK_E + ['Prudential','Symphony','Northeastern University','Museum of Fine Arts','Longwood Medical Area',
    'Brigham Circle','Fenwood Road','Mission Park','Riverway','Back of the Hill','Heath Street']

def hav(a, b):
    R = 6371000.0
    la1, lo1 = map(math.radians, a); la2, lo2 = map(math.radians, b)
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h))

# Places (approximate geocodes)
P = {
 '77 Massachusetts Ave (MIT)': (42.35910, -71.09350),
 "Polcari's Coffee, 105 Salem St": (42.36365, -71.05575),
 'La Saison, 221 Main St, Charlestown': (42.37620, -71.06550),
 'Copley Place / Copley Sq': (42.34990, -71.07750),
 'Yamato II, 545 Boylston St': (42.35030, -71.07570),
}

# Street routes traced along the walking network (lat, lon waypoints)
ROUTES = {
 ('mit', 'Kendall/MIT'): [P['77 Massachusetts Ave (MIT)'], (42.3596, -71.0921), (42.3608, -71.0889), (42.3614, -71.0880), (42.3623, -71.0876), (42.3625, -71.0862)],
 ('mit', 'Central'): [P['77 Massachusetts Ave (MIT)'], (42.3606, -71.0955), (42.3632, -71.1002), (42.3650, -71.1030), S['Central']],
 ('mit', 'Hynes Convention Center'): [P['77 Massachusetts Ave (MIT)'], (42.3575, -71.0928), (42.3509, -71.0893), (42.3485, -71.0884), S['Hynes Convention Center']],
 ('mit', 'Yamato (walk)'): [P['77 Massachusetts Ave (MIT)'], (42.3575, -71.0928), (42.3509, -71.0893), (42.3485, -71.0884), (42.3474, -71.0868), (42.3489, -71.0820), (42.3500, -71.0776), P['Yamato II, 545 Boylston St']],
 ('cp', 'Yamato II'): [S['Copley'], P['Yamato II, 545 Boylston St']],
 ('mit', 'Copley (walk)'): [P['77 Massachusetts Ave (MIT)'], (42.3575, -71.0928), (42.3509, -71.0893), (42.3485, -71.0884), (42.3474, -71.0868), (42.3489, -71.0820), S['Copley']],
 ('ne', 'Haymarket'): [P["Polcari's Coffee, 105 Salem St"], (42.3627, -71.0570), (42.3628, -71.0580), S['Haymarket']],
 ('ne', 'North Station'): [P["Polcari's Coffee, 105 Salem St"], (42.3646, -71.0570), (42.3656, -71.0597), S['North Station']],
 ('ne', 'Government Center'): [P["Polcari's Coffee, 105 Salem St"], (42.3627, -71.0570), (42.3611, -71.0576), (42.3601, -71.0585), S['Government Center']],
 ('bb', 'Copley Place'): [S['Back Bay'], (42.3478, -71.0761), (42.3490, -71.0769), P['Copley Place / Copley Sq']],
}
def route_len(pts): return sum(hav(a, b) for a, b in zip(pts, pts[1:]))
