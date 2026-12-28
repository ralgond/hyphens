"""Regenerate tests/en_us_vectors.rs.

Cross-validates the Rust matcher against pyphen (libhyphen's authoritative
Python port). pyphen ships the same LibreOffice en-US pattern base as
gecko-dev's hyph_en_US.dic; the two files only differ in apostrophe-tail
patterns, so this table excludes apostrophe words.

Important: pyphen's own left/right filter defaults to 2/2 and ignores the
.dic header, so we take *raw* pattern positions from pyphen's HyphDict and
apply the header limits (LEFTHYPHENMIN=2, RIGHTHYPHENMIN=3) ourselves --
exactly what the Rust implementation does.

Usage: python tests/gen_en_us_vectors.py
"""

import random

import pyphen

LEFT = 2
RIGHT = 3

WORDS = """
hyphenation hyphen hyphenated hyphenating documentation internationalization
computer computation computable computing programmer programming
architecture architectural architect architecturally dictionary dictionaries
algorithm algorithmic algorithms data structure structures structured
resource resources management manager managing development developer
developing developed testing tester tested testable framework frameworks
library libraries language languages compiler compilers compilation
interpreter interpreted interpreting virtual machine machines mechanical
mechanism memory memories memorial memorize memorable segmentation segment
pagination pages page layout layouts engine engines rendering rendered
render parser parsing parsed parse lexical syntax syntactic semantic
semantics analysis analyses analytical analyze analyzer network networks
networking protocol protocols Internet interconnection connected
connection connectivity disconnect wireless browser browsers browsing
server servers client clients service services serving served request
requests requesting requested response responses responsive responsibility
responsible thread threads threading threaded process processes processing
processor multiprocessor parallel parallelize parallelized concurrency
concurrent synchronization synchronous asynchronous sequential synchronous
operating system systems systematic filesystem directory directories
filesystems configuration configurable configurations environment
environments environmental variable variables value values evaluation
evaluator evaluate declaration declarations declared declaring declare
definition definitions defined defining define function functions
functional functionality procedure procedures recursive recursively
recursion iteration iterative iterate iterator iterators enumerator
enumeration generic generics generalization generalized specialize
specialized specialization polymorphism polymorphic inheritance inherited
inherit encapsulation encapsulated abstraction abstract interface
interfaces implementation implementations implement implemented
instantiation instance instances instantiate constructor constructors
destructor destructors reference referenced referencing refer pointers
pointer arithmetic operator operators operand operands expression
expressions statement statements conditional conditionals unconditional
iteration iterations loop loops looping arrays array string strings
character characters integer integers floating decimal binary hexadecimal
octal boolean booleans logical bitwise shift shifts shifting mask masks
masked masking buffer buffers buffering buffered stream streams streaming
packet packets packetized frame frames framing header headers payload
payloads checksum cryptographic cryptography cipher ciphers encrypted
encryption decrypt decrypted decryption authentication authenticated
authenticator authorization authorized unauthorized certificate
certificates certification digital signature signatures sign signed
signing verification verify verified verifier hash hashing hashed
database databases query queries queried querying transaction transactions
transactional consistency consistent inconsistent isolation isolated
durable durability atomic atomicity commit commits committed committing
rollback rollbacks index indices indexed indexing replicate replication
replicated cluster clusters clustering distributed distribution distribute
scalable scalability scalability scalable throughput latency bandwidth
performance performant optimization optimized optimizer optimizing
profiling profiler benchmark benchmarks benchmarking latency throughput
measurable measurement measure measured cache caches cached caching
memoization invalidate invalidation eviction evict policy policies
heuristic heuristics approximation approximate approximated hierarchy
hierarchies hierarchical tree trees binary balanced balancing rebalance
rebalancing rotation rotations traversal traversals preorder inorder
postorder depth breadth search searches searching searched searcher
sorting sorted sorter sorts insertion merges merge quick heap heaps
partition partitioning pivot comparison compare compared comparator
complexity complexities asymptotic logarithmic linear quadratic cubic
exponential polynomial constant amortized analysis average worst best case
correctness correctness incorrect invariant invariants precondition
postconditions assertion assertions assert debugging debugger breakpoint
stepping step trace traces tracing logger logging logs logged log
monitor monitors monitoring monitored observability metrics metric
telemetry telemetries alert alerts alerting alarm alarms notification
notifications notified notify subscriber subscribers subscription publish
publisher published publishing subscribe message messages messaging messager
queue queues queued enqueue dequeue stack stacks pushed push pop pops
overflow underflow recursion recursive mathematics mathematical
mathematician arithmetic geometric geometry algebra algebraic calculus
differential integral integration derivative differentiate statistics
statistical probability probabilistic stochastic random randomized
randomness entropy sample samples sampling sampled population populations
distribution distributions distributed normal gaussian binomial poisson
variance covariance correlation regression regressions classifier
classification classify classified clustering cluster dimensional
dimensions dimensionality reduction reduced reduce transforms
transformation transformed fourier laplace wavelet compression compressed
compressor decompress decompression entropy coding codecs codec video
audio image images imaging pixel pixels voxel resolution resolutions
raster rasterization vector vectors vectorized rasterize rasterized
shader shaders shading vertex vertices fragment fragments pipeline
pipelines composition compositing composite opacity transparent
transparency translucent gradient gradients interpolate interpolated
interpolation curve curves bezier spline splines polygon polygons
polyhedron tessellation tessellated texture textures textured texturing
mipmap mipmaps anisotropic filtering antialiasing aliased subpixel
render viewport viewports projection projections orthographic perspective
camera cameras transformation matrix matrices transformations translate
rotation rotate scaling scaled scale homogeneous coordinates coordinate
quaternion quaternions interpolation extrapolation geometry geometries
triangulation triangulated triangulate mesh meshes subdivision surface
surfaces curvature curvilinear volumetric particle particles simulation
simulations simulated simulator physics physical mechanics mechanism
dynamics dynamic kinematics collision collisions collided colliding
rigidbody softbody deformable deformation deform constraint constraints
constrainted solver solvers solving solved iterative impulses impulse
friction frictional restitution bounce bouncing gravity gravitational
velocity velocities acceleration momentum angular linear torque force
forces mass masses energy energies kinetic potential thermodynamic
thermodynamics entropy enthalpy temperature pressures pressure vacuum
optics optical lens lenses refraction reflection reflected refractive
chromatic aberration dispersion interference diffracted diffraction
polarization polarized photon photons quantum quanta mechanics
electromagnetic electrostatic magnetic magnetism electric electrical
electrons electron protons proton neutrons neutron atom atoms atomic
molecular molecule molecules chemistry chemical chemically reaction
reactions catalysis catalyst enzymes enzyme organic inorganic synthesis
synthesize synthetic polymer polymers monomer protein proteins amino
chromosome chromosomes genome genomes gene genes genetic genetics
heredity inherited mutation mutations mutants mutant evolution
evolutionary evolve evolved evolving organism organisms biology
biological biologist physiology physiological anatomy anatomical
neurology neurological neurons neuron synapse synapses cortex cortical
cerebellum hippocampus psychology psychological psychiatrist cognition
cognitive recognize recognition perceived perception sensory sensation
consciousness subconscious attention attentiveness memory mnemonic
learning learned learner learners teach teachers teaching educational
education academy academic academics university universities college
colleges student students studied studies study studying researcher
research researches researching scholarship scholarly journal journals
publication publications published publisher publishers article articles
manuscript thesis dissertation conference conferences proceedings
workshop workshops seminar seminars curriculum curricula syllabus
examination examinations examined examine examiner homework assignment
assignments lecture lectures lecturer laboratory laboratories experiment
experimental experiments control controlled placebo efficacy effective
effectiveness ineffective treatment treatments therapy therapeutic
diagnosis diagnoses diagnostic diagnosed diagnose prognostic prognosis
symptom symptoms syndrome diseases disease pathology pathological
pathogen pathogens infectious infection infections immune immunity
immunology autoimmune inflammation inflammatory chronic acute malignant
benign tumor tumors carcinoma lesions lesion clinical clinician clinicians
patient patients hospitalized hospital hospitals surgical surgery
surgeon surgeons anesthesia anesthetic antibiotics antibiotic viral
bacteria bacterial viral fungus fungi parasitic parasite parasites
cardiology cardiac cardiovascular respiration respiratory pulmonary
renal hepatic gastrointestinal neurological psychiatric pediatric
geriatric oncology oncologist dosage doses dose medication medications
pharmaceutical pharmaceuticals pharmacy pharmacist prescription
prescriptions tablet capsules capsule injection injections vaccine
vaccines vaccination vaccinated immunity immunization antibody
antibodies organism microorganisms epidemic pandemic endemic
contagious quarantine isolation incubation vector mosquitoes mosquito
sanitation hygiene hygienic disinfect disinfectant sterile sterilized
contamination contaminated decontaminated purification purified purify
filtration filtered filter distillation distilled evaporation condenses
condensation precipitation humidity humidification dehydration hydrated
hydrogen oxygen nitrogen carbon silicon aluminium aluminum copper iron
gold silver platinum titanium zinc magnesium calcium potassium sodium
chlorine fluorine iodine helium neon argon krypton radon uranium
plutonium lithium beryllium boron phosphorus sulfur sulphur selenium
bromine strontium barium radium osmium iridium palladium rhodium
manganese chromium vanadium nickel cobalt cadmium mercury lead tin
mineral minerals ore ores alloy alloys metallic metallurgy ceramic
ceramics glass glasses crystal crystals crystalline amorphous polymer
composite composites nanotechnology nanoscale microstructure
semiconductor semiconductors superconductor superconductors diode
diodes transistor transistors capacitor capacitors resistor resistors
inductor inductors transformer transformers voltage voltages current
amperage wattage watts kilowatt megawatt gigawatt frequency frequencies
hertz kilohertz megahertz gigahertz terahertz wavelength wavelengths
spectrum spectra spectroscopy ultrasonic infrasonic acoustic acoustics
vibration vibrations resonant resonance damping damped oscillator
oscillators modulation modulated modulator demodulation amplitude
frequency phase phases phased antenna antennas transmitter transmitted
transmission receiver receiving reception broadcasting broadcast
satellite satellites orbit orbits orbital orbiting trajectory
trajectories escape velocity cosmology cosmic cosmological astronomy
astronomer astronomical telescope telescopes observatory observatories
galaxy galaxies galactic intergalactic interstellar stellar nebula
nebulae supernova supernovas quasar quasars pulsar pulsars blackholes
blackhole singularity singularities gravitational relativity relativistic
einstein newtonian keplerian thermonuclear fusion fission reactor
reactors radioactive radioactivity isotope isotopes half-life decay
decaying emissions emitted emit radiation irradiance spectrum
photosynthesis chlorophyll pigment pigments biodegradable ecology
ecological ecosystems ecosystem biodiversity environment environmental
conservation preserved preservation wildlife habitat habitats endangered
extinction extinct sustainability sustainable renewable recyclable
recycling compost composting landfill landfills pollution pollutants
contaminants greenhouse gases emissions carbon dioxide methane ozone
deforestation reforestation afforestation desertification erosion eroded
sediment sediments sedimentary igneous metamorphic magma lava volcanic
volcano volcanoes earthquake earthquakes seismic seismology seismograph
tsunami hurricanes hurricane typhoon tornado tornadoes cyclone cyclones
monsoon monsoons climate climates climatic weather meteorology
meteorological precipitation rainfall snowfall humidity temperature
continental oceanic tropical subtropical arctic antarctic polar glaciers
glacier glacial icebergs iceberg permafrost tundra taiga steppe savanna
rainforest rainforests jungle jungles desert desserts delta deltas
estuary estuaries watershed watersheds aquifer aquifers groundwater
geology geological geologist geographers geography geographic
topography topographic cartography maps mapped mapping longitude
latitude meridian meridians equator hemisphere hemispheres tropics
tropic cancer capricorn horizon horizons altitude altitudes elevation
depression tectonic plates plate subduction fault faults faulting
magma mantle crust core lithosphere asthenosphere stratigraphy fossils
fossil paleontology paleontological dinosaurs dinosaur jurassic
cretaceous triassic cambrian precambrian epoch epochs era eras eon
geological archeology archeological medieval ancient antiquity antique
antiques prehistoric history historical historian historians
chronology chronological dynasties dynasty empire empires emperor
empress kingdom kingdoms monarch monarchs monarchy republic republics
democracy democratic democracies constitution constitutional parliament
parliamentary congress congressional senate senatorial legislation
legislative legislature judiciary judicial executive administrative
administration bureaucracy bureaucratic federal federation confederation
sovereignty sovereign sovereigns independence independent colonial
colonization colonized imperial imperialism nationalism patriotic
patriotism revolution revolutionary revolutions uprising rebellion
insurrection coup coups d'etat regime regimes tyranny tyrant tyrants
dictatorship dictator oligarchy aristocracy plutocracy theocracy
democracy socialism capitalism communist communism fascism fascist
liberal liberalism conservative conservatism libertarian centrist
moderate radical radicals extremist extremists ideology ideologies
political politics politician politicians partisan bipartisan
diplomacy diplomatic diplomat diplomats ambassador ambassadors embassy
embassies treaty treaties alliance alliances allied coalition
sanctions embargo embargoes negotiation negotiations negotiated
mediation mediated arbitrator arbitration compromise compromised
consensus conciliation detente appeasement isolationism intervention
humanitarian refugees refugee asylum immigrant immigrants emigration
migration migrated migrate diaspora expatriate citizenship naturalized
naturalization passport passports visa visas borders border boundary
boundaries frontier frontiers territory territories territorial
sovereignty jurisdiction jurisdictions jurisdictionally extradition
espionage intelligence counterintelligence surveillance reconnaissance
intercepted decryption cryptanalysis steganography propaganda
disinformation misinformation censorship censored censor censors
journalism journalist journalists editorial editorials columnist
correspondent correspondents anchorman newscast broadcasting
telecommunication telecommunications wireless telegraph telephone
telephony cellular mobile smartphone laptops laptop desktop desktops
workstation workstations mainframe supercomputer minicomputer
microcomputer microcontroller processor processors microprocessor
chipset chipsets chipset motherboard motherboards peripherals
peripheral keyboard keyboards mouse mice monitor monitors projector
projectors printer printers scanner scanners cartridge toner inkjet
laser plotter modem routers router switch switches hub hubs ethernet
broadband dialup wireless bluetooth infrared ultrasound fiber fibre
optic optical coaxial twisted pairing pairings infrastructure
cybersecurity cyber cyberattack malware ransomware trojan trojans
worm worms viruses virus spyware adware botnet botnets phishing
firewall firewalls proxy proxies vpn encryption encrypted tunneling
tunnelled authentication multifactor biometrics biometric fingerprint
retina facial recognition surveillance geolocation gps gnss
satellite navigation cartography topography geography geopolitical
economics economy economies economical economist economists
macroeconomics microeconomics Keynesian monetarist fiscal monetary
supply demand equilibrium disequilibrium surplus deficits deficit
inflation deflation stagflation recession depressions depression
unemployment employment employed employees employer employers
workforce labor labour unions unionized strikes striker strikers
negotiations collective bargaining contracts contractual contractor
subcontractor outsourcing insourced insourcing manufacturing
manufactured manufacturer manufacturers industrial industrialization
industries industry agricultural agriculture agrarian farming
farmers farms livestock poultry fisheries fishery aquaculture
horticulture forestry timber logging lumber plywood carpentry
masonry masonry plastering roofing electrician plumbers plumbing
welding welder machinist machining lathe milling grinder grinding
foundry forging casting castings smelting refining refinery
petrochemical petroleum diesel gasoline unleaded octane kerosene
lubricants lubricant grease asphalt bitumen tar concrete cement
mortar bricks bricklayer ceramics porcelain stoneware earthenware
textiles textile fabrics fabric cotton wool silk linen polyester
nylon rayon spandex denim leather suede fur feathers downy
insulation insulators insulating thermal conductivity conductive
convection convector radiators radiator thermostats thermostat
ventilation ventilating air conditioning humidifier dehumidifier
refrigerator freezers freezer refrigeration cryogenic cryogenics
liquefaction liquefied gaseous gases plasma plasmas supercritical
transcritical catalytic hydrogenation dehydrogenation oxidation
oxidized oxidizing reduction reducer reducers anode anodes cathode
cathodes electrode electrodes electrolyte electrolysis galvanic
corrosion corroded corroding rusting rusts passivation passivated
anodizing anodized plating plated plating electroplating
metallization metallized sputtering sputtered deposited deposition
evaporated evaporation sputter sputtered lithography lithographic
photolithography photoresist etching etched etchant ion implantation
doping dopants dopant semiconductors intrinsic extrinsic p-type n-type
junction junctions depletion inversion accumulation inversion layer
tunneling tunnelled quantum wells wells confinement confinement
heterostructure superlattice epitaxy epitaxial deposited CVD PVD
ALD molecular beam MBE sputtering evaporation sublimation
crystallization crystallized monocrystalline polycrystalline
epitaxial wafer wafers substrate substrates dies dice packaging
packaged flip-chip wirebond wirebonding die-attach underfill
encapsulation encapsulated molding molded substrates laminates
lamination prepreg solder soldering reflow reflowing wave selective
paste flux residues cleaning cleanliness ultrasonic megasonic
deionized distilled purified rinsing rinsed dryer drying dehydrated
dehydration getters gettering activated activation passivation
planarization polished polishing CMP slurry pad conditioner
endpoint detection interferometry ellipsometry reflectometry
spectrophotometry scatterometry metrology metrological calibrations
calibrated calibrators standards traceable uncertainty uncertainties
precision accuracy accurate exactness exact systematic random errors
error correction corrected correcting detect detects detector
detectors sensitivity sensitive specificity diagnosing prognosis
treatment therapeutic dosage titration titrated titrimetric
gravimetric volumetric volumetrically analytical analytes matrix
matrices interferents interference masking digestion digested
dissolution dissolved solubility soluble insoluble precipitation
precipitates centrifugation centrifuged supernatant decanted
filtrates filtrate membrane membranes dialysis osmosis reverse
permeability permeate retentate ultrafiltration nanofiltration
microfiltration chromatography chromatographic elution eluted
eluents mobile stationary phases columns packing resins resin
adsorption adsorbed absorbent desorption ion-exchange chelation
chelating complexation complexes ligands ligand coordination
coordination organometallic catalytic catalysts enzymes enzymatic
substrates specificity active sites inhibitors inhibition inhibited
activators activation allosteric competitive uncompetitive
noncompetitive inhibition feedback inhibition endproduct
intermediates intermediate metabolism metabolic catabolism anabolism
anabolic catabolic glycolysis gluconeogenesis ketogenesis
lipogenesis lipolysis beta-oxidation citric cycle Krebs electron
transport chain oxidative phosphorylation ATP synthase proton
gradient chemiosmotic mitochondria mitochondrial chloroplasts
photosynthetic light-dependent independent Calvin Benson fixation
ribulose carboxylase oxygenase transpiration stomata stomatal
guard cells xylem phloem vascular cambium meristem apical lateral
root shoot tips auxins cytokinins gibberellins ethylene abscisic
germination dormancy photoperiodism circadian nyctinasty
thigmotropism gravitropism phototropism hydrotropism chemotropism
mimosa venus flytrap pitcher sundew bladderworts butterworts
carnivorous herbivorous omnivorous detritivores decomposers
saprotrophs symbiosis symbiotic mutualism commensalism parasitism
parasitoidism predation predators prey camouflage mimicry aposematic
crypsis nocturnal diurnal crepuscular arboreal terrestrial aquatic
amphibious reptiles reptilian avian mammals mammalia monotremes
marsupials placentals cetaceans primates hominids homo sapiens
neanderthal denisovans australopithecus habilis erectus ergaster
skeleton skeletal musculature muscular tendons ligaments cartilage
osteoblasts osteoclasts osteocytes periosteum endosteum marrow
hematopoiesis erythrocytes leukocytes thrombocytes platelets
hemoglobin hemoglobinuria plasma serum albumin globulins fibrinogen
clotting coagulation cascade thrombin fibrin plasmin anticoagulants
heparin warfarin aspirin thrombolytic embolism embolus thrombus
ischemia ischemic infarction necrosis apoptosis autophagy
senescence aging gerontology telomeres telomerase senescent
longevity life span expectancy centenarian supercentenarian
biogerontologists caloric restriction fasting intermittent ketogenic
mediterranean diets dietary nutrition nutrients malnutrition
kwashiorkor marasmus scurvy rickets beriberi pellagra night
blindness xerophthalmia goiter cretinism anemia anaemia iron
deficiency folate cobalamin thiamine riboflavin niacin pantothenic
biotin choline inositol carnitine taurine creatine glutamine
arginine lysine methionine phenylalanine tyrosine tryptophan
histidine proline serine threonine leucine isoleucine valine
alanine glycine aspartate asparagine glutamate cysteine selenium
antioxidants antioxidant free oxidative stress reactive species
peroxides superoxide dismutase catalase glutathione peroxidase
reductase transferase hydrolase lyase ligase isomerase enzymes
kinetics Michaelis Menten Km Vmax Lineweaver Burk Eadie Hofstee
competitive inhibition allosteric cooperativity sigmoidal
hyperbolic saturation substrate concentration velocity initial rates
progress curves presteady state steady burst lag phases ordered
ping pong mechanisms isotope effects kinetic isotope solvent
viscosity dielectric ionic strength pH buffering buffers buffer
capacity Henderson Hasselbalch equivalence titration curves
indicators phenolphthalein methyl orange litmus paper electrometric
potentiometric conductometric amperometric coulometric
voltammetric polarography cyclic voltammetry impedance
spectroelectrochemistry chronocoulometry chronoamperometry
differential pulse square wave stripping voltammetry anodic
cathodic corrosion passivation pitting crevice galvanic couples
sacrificial impressed current cathodic protection inhibitors
coatings painting galvanizing zincing chromating phosphating
anodizing anodized powder coating electrocoating electrostatic
spraying dipping dip spin spray brushing roll coating curtain
coating extrusion extruded injection molding blow molding
thermoforming vacuum forming compression transfer rotational
slush casting investment die casting permanent mold sand casting
lost foam shell molding full mold ceramic plaster graphite molds
cores coreless induction crucible reverberatory cupola electric
arc resistance induction melting pouring ladles ingots billets
blooms slabs continuous castings direct reduction smelting blast
furnaces coke ovens sintering pelletizing briquetting nodulizing
calcination roasting leaching bioleaching heap dump vat agitation
autoclaves pressure oxidation thiosulfate thiourea halide
chlorination chlorinating bromination iodination fluorination
electrowinning electrorefining electroslag remelting vacuum arc
degassing desulfurization dephosphorization ladle refining
continuous casting thin slab strip casters twin roll belt
wheel band saws hacksaws circular blades blades cutting laser
plasma waterjet abrasive diamond wire electron beam ion
ultrasonic machining electrical discharge wire EDM ECM grinding
honing lapping polishing buffing deburring tumbling blasting
shot sand grit bead peening burnishing knurling threading
tapping drilling boring reaming broaching planing shaping
slotting gear hobbing shaping shaving grinding lapping
extrusion drawing swaging upsetting forging rolling mills
cold hot warm pilgering tube seamless welded pipes pipe
fittings flanges valves valve actuators pneumatic hydraulic
solenoid proportional servo butterfly ball globe gate check
needle plug diaphragm pinch knife gate sluice penstock
centrifugal positive displacement reciprocating rotary screw
vane lobe gear peristaltic diaphragm metering dosing injection
progressive cavity multistage single double suction submersible
axial radial mixed flow turbopumps compressors blowers fans
ejectors eductors venturi orifice nozzles flowmeters rotameters
turbine vortex magnetic coriolis ultrasonic thermal dispersion
mass velocity pressure differential pitot static Venturi
annubar averaging flow nozzles sonic critical choked
choking cavitation flashing NPSH net positive suction head
recirculation minimum bypass surge antisurge stonewall
operating points curves characteristic affinity laws similarity
specific speed suction energy rotordynamics critical speeds
imbalance balancing flexible rigid couplings alignment
bearings journal ball roller needle spherical tapered thrust
sleeve bushings babbit hydrodynamic hydrostatic aerostatic
magnetic gas foil air foil tilting pad lemon bore elliptical
pressure dam offset halves three lobe four lobe interlocking
noninterlocking squeeze film dampers viscous squeeze shock
mounts isolators resilient vibration damping dynamic absorbers
tuned mass TMD impact snubbers limiters stops detents latches
springs helical compression extension torsion disc Belleville
volute spiral constant force gas nitrogen air coil flat
wave washer finger garter cantilever simply supported clamped
guided free fixed pinned boundary conditions superposition
reciprocity Maxwell Betti influence lines Mohr strain stress
stress strain Young Poisson modulus shear bulk Lame
principal plane circle Mohr maximum shear octahedral von Mises
Tresca yield criteria failure theories fatigue S-N endurance
limit low high cycle thermal mechanical corrosion fretting
galling erosion cavitation impingement stress corrosion
cracking SCC hydrogen embrittlement HIC hydride cracking
delayed fracture brittle ductile transition Charpy Izod
toughness fracture mechanics KIC J integral CTOD R curves
Paris crack growth threshold AK stress intensity factor
compliance unloading elastic plastic J dominant K dominant
small scale yielding constraint Q stress triaxiality
cleavage quasi-brittle fiber reinforced concrete composites
laminated sandwich honeycomb foam cores syntactic foams
metal matrix ceramic matrix polymer reinforced FRP CFRP GFRP
aramid Kevlar Spectra Dyneema Zylon PBO UHMWPE polyethylene
polypropylene polystyrene polyurethane polycarbonate ABS PVC
PET nylon Kevlar epoxy phenolic polyester vinylester cyanate
ester bismaleimide BMI polyimide PEEK PEI PPS PSU PES
polysulfone polyethersulfone acetal POM nylon polyamide
polyethylene terephthalate glycol PBT PLA PHA PBS PHB
biodegradable compostable photodegradable oxo-degradable
recyclable thermoplastics thermosets elastomers rubbers
silicone fluoroelastomers Viton nitrile Buna EPDM SBR
natural isoprene butadiene chloroprene polychloroprene
hypalon butyl halogenated chlorosulfonated polyurethane
millable gum vulcanization curing crosslinking peroxide
sulfur radiation moisture addition condensation step growth
chain living anionic cationic radical coordination
metallocene Ziegler Natta single site catalysts
stereospecific isotactic syndiotactic atactic stereochemistry
tacticity regioregularity regioselectivity chemoselectivity
enantioselectivity diastereoselectivity racemic resolution
chiral chirality stereocenters stereoisomers enantiomers
diastereomers epimers anomers conformers rotamers atropisomers
meso achiral prochiral pseudoasymmetric homotopic enantiotopic
diastereotopic NMR nuclear magnetic resonance spectroscopy
proton carbon DEPT COSY NOESY ROESY TOCSY HSQC HMBC INADEQUATE
2D two-dimensional correlation coupling constants scalar
dipolar J coupling chemical shifts TMS reference downfield
upfield shielding deshielding anisotropy aromaticity ring
current diamagnetic paramagnetic ferromagnetic antiferro
ferrimagnetic superparamagnetic Curie Neel temperatures
hysteresis loops coercivity remanence saturation magnetization
domain walls Bloch Neel types bubble garnets ferrites
soft hard magnetic recording read write heads tapes disks
MRAM STT SOT spintronics spin orbit torque giant tunneling
magnetoresistance GMR TMR spin valves CPP CIP geometries
exchange bias interlayer coupling RKKY oscillations
Dzyaloshinskii Moriya skyrmions antiskyrmions bobbers
hopfions merons bimerons domain skyrmionics racetrack
memory logic synaptic neuromorphic computing in-memory
analog digital mixed signal ADC DAC sampling quantization
resolution Nyquist aliasing anti-aliasing filter cut-off
bandwidth passband stopband ripple attenuation transition
elliptic Chebyshev Butterworth Bessel Legendre Gaussian
windowing Hamming Hanning Blackman Kaiser Lanczos rectangular
triangular Bartlett Tukey flat-top cosine roll-off
oversampling undersampling decimation interpolation
polyphase cascaded integrator comb CIC half-band Nyquist
folding dither noise shaping sigma delta modulators
quantization error distortion harmonic THD IMD SNR SFDR
ENOB dynamic range spurious free intermodulation jitter
phase noise settling time aperture conversion rate
throughput latency pipeline flash successive approximation
SAR dual slope integrating voltage frequency time
capacitance resistance ratio bridges Kelvin Wheatstone
Kelvin-Varley potentiometric ratiometric autozero chopper
auto-calibration correlated double sampling CDS ping pong
cyclic algorithmic redundant signed digit carry save
look-ahead Kogge Stone Brent Kung prefix adders multipliers
Booth Wallace Dadda tree array serial parallel pipelined
MAC multiply accumulate Fused FP floating point IEEE
754 denormals NaN infinity rounding modes directed
nearest even ties away zero underflow overflow gradual
exception flags traps quiet signaling sNaN qNaN
extended precision double single half bfloat tf32
block floating scaling fixed point Q format fractional
integer two's complement ones' sign magnitude offset
binary coded decimal BCD packed unpacked excess
 Gray code reflected unit distance error correcting
 Hamming SECDED Reed Solomon BCH convolutional turbo
 LDPC low density parity check Viterbi BCJR soft hard
 decision syndrome generator polynomials primitive
 Galois fields GF extension irreducible minimal
 cyclotomic cosets trace norm basis polynomial normal
 dual self-dual orthogonal maximum distance separable
 MDS Reed Muller Walsh Hadamard Fourier discrete DFT
 FFT fast radix Cooley Tukey twiddle factors butterflies
 DIF DIT decimation in time frequency mixed split prime
 factor Bluestein Rader Winograd chirp z transform
 Goertzel sliding DFT zoom CZT wavelet discrete DWT
 continuous CWT Haar Daubechies Symlet Coiflet biorthogonal
 lifting scheme integer reversible quantization embedded
 zerotree EZW SPIHT set partitioning JPEG2000 codecs
 compression entropy Huffman arithmetic range coding
 ANS asymmetric numeral systems tANS rANS stream block
 dictionary LZ77 LZ78 LZW deflate gzip zlib bzip2
 Brotli Zstandard LZ4 Snappy Lempel Ziv Markov context
 mixing PPM CTW prediction by partial matching switching
 geometric context Bernoulli logistic Gaussian mixtures
 Bayesian Dirichlet priors conjugate hyperparameters
 variational inference MCMC Markov chain Monte Carlo
 Metropolis Hastings Gibbs slice Hamiltonian Monte Carlo
 HMC NUTS no U-turn Langevin diffusion stochastic
 gradient descent SGD momentum Nesterov Adam AdamW
 RMSprop Adagrad Adadelta Adamax Nadam AMSGrad Lion
 sign momentum Lookahead SWA stochastic weight averaging
 EMA exponential moving Polyak averaging cyclical
 learning rates warm restarts cosine decay step schedule
 plateau reduce on plateau lambda one-cycle super-convergence
 batch mini-batch gradient accumulation data parallelism
 model tensor pipeline expert MoE mixture of experts
 sharding partitioning sparsity pruning unstructured
 structured magnitude weight decay L1 L2 elastic net
 dropout regularization early stopping cross-validation
 k-fold leave-one-out bootstrap bagging boosting AdaBoost
 gradient boosting XGBoost LightGBM CatBoost stacking
 blending ensemble voting averaging mixture calibration
 isotonic Platt scaling temperature label smoothing
 focal loss dice cross-entropy KL divergence Jensen
 Shannon entropy perplexity bits nats Hartley
 mutual information KL JS Wasserstein total variation
 Hellinger Bhattacharyya Mahalanobis cosine similarity
 Pearson Spearman Kendall tau rank correlation
 mutual information pointwise PMI NPMI TF IDF BM25
 Okapi Robertson Sparck Jones language modeling
 n-grams unigrams bigrams trigrams skip-grams
 word2vec GloVe fastText subword BPE byte pair
 encoding WordPiece SentencePiece unigram LM tokenization
 stemming lemmatization Porter Snowball Lancaster
 stop words bag of words TFIDF hashing vectorizers
 BM25 Latent Dirichlet allocation LDA SVD truncated
 PCA principal component analysis ICA independent
 components NMF non-negative matrix factorization
 t-SNE UMAP embeddings manifold Isomap LLE locally
 linear embedding spectral Laplacian eigenmaps diffusion
 maps random projections Johnson Lindenstrauss
 clustering k-means k-medians k-medoids PAM CLARA
 CLARANS fuzzy c-means GMM EM expectation maximization
 hierarchical agglomerative divisive linkage single
 complete average Ward centroid median DBSCAN OPTICS
 HDBSCAN density reachability core border noise points
 silhouette Davies Bouldin Calinski Harabasz gap statistic
 elbow silhouette BIC AIC model selection overfitting
 underfitting bias variance tradeoff learning curves
 validation curves hyperparameter optimization grid
 random search Bayesian optimization Gaussian processes
 TPE tree Parzen evolution strategies CMA-ES genetic
 algorithms differential evolution particle swarm
 ant colony simulated annealing tabu search greedy
 local beam best-first A* Dijkstra Bellman Ford
 Floyd Warshall Johnson APSP shortest path spanning
 tree Kruskal Prim Boruvka maximum flow Ford Fulkerson
 Edmonds Karp Dinic push relabel min cut max flow
 bipartite matching Hopcroft Karp Kuhn assignment
 Hungarian auction stable marriage Gale Shapley
 topological sort DAG SCC strongly connected Tarjan
 Kosaraju bridges articulation points biconnected
 Eulerian Hamiltonian traveling salesman TSP NP hard
 complete approximation algorithms heuristics greedy
 2-opt 3-opt simulated annealing genetic Christofides
 MST Held Karp branch bound dynamic programming
 memoization knapsack subset sum longest common
 subsequence LCS edit distance Levenshtein Hamming
 Damerau Jaro Winkler Smith Waterman Needleman Wunsch
 global local semi-global alignment affine gap
 penalties substitution matrices BLOSUM PAM scoring
 pairwise multiple sequence alignment MSA progressive
 iterative consistency CLUSTAL MUSCLE MAFFT T-Coffee
 phylogenetic trees neighbor joining UPGMA maximum
 parsimony likelihood Bayesian inference bootstrapping
 jackknifing SH-like aLRT ultrafast bootstrap
 quartet puzzling consensus splits networks reticulate
 recombination gene trees species coalescent incomplete
 lineage sorting introgression hybridization adaptive
 radiation punctuated equilibrium gradualism stasis
 speciation allopatric sympatric parapatric peripatric
 vicariance dispersal founder effect bottlenecks genetic
 drift migration selection neutrality nearly neutral
 balancing frequency dependent disruptive stabilizing
 directional sexual kin group selection inclusive
 fitness Hamilton rule reciprocal altruism selfish
 gene meme memetics epigenetics methylation acetylation
 phosphorylation ubiquitination sumoylation neddylation
 glycosylation hydroxylation carboxylation lipidation
 prenylation farnesyl geranylgeranyl myristoylation
 palmitoylation GPI anchors signal peptides transit
 peptides secretion pathways ER endoplasmic reticulum
 Golgi apparatus vesicles exocytosis endocytosis
 phagocytosis pinocytosis autophagy lysosomes
 peroxisomes glyoxysomes vacuoles plastids mitochondria
 chloroplasts nuclei nucleolus ribosomes cytoskeleton
 microtubules actin filaments intermediate keratin
 vimentin desmin lamins septins motor proteins kinesin
 dynein myosin ATPases GTPases Rab Rho Ran signaling
 cascades MAPK PI3K Akt mTOR AMPK JAK STAT Wnt
 Hedgehog Notch TGF beta BMP FGF EGF PDGF VEGF
 insulin glucagon leptin ghrelin adiponectin
 cytokines interleukins interferons TNF chemokines
 toll-like receptors TLR RIG MDA MAVS inflammasomes
 NF-kB IKK IkB ubiquitination proteasome degradation
 SUMO NEDD8 ISG15 autophagy ubiquitin proteasome system
 UPS ERAD unfolded protein response PERK IRE1 ATF6
 chaperones HSP70 HSP90 BiP calnexin calreticulin
 protein folding misfolding aggregation amyloid prions
 tau alpha-synuclein huntingtin polyQ spinocerebellar
 ataxias Alzheimer's Parkinson's Huntington's Lou
 Gehrig ALS frontotemporal dementia Lewy bodies
 vascular mixed Creutzfeldt Jakob CJD BSE vCJD
 kuru scrapie chronic wasting disease transmissible
 spongiform encephalopathies prion strains species
 barrier conversion templating cofactors lipids RNA
 mitochondria nucleus trafficking vesicular SNARE
 synaptotagmin complexins Munc13 RIM Bassoon Piccolo
 active zone synaptic vesicles endosomes lysosomes
 autophagosomes mitophagy pexophagy ER-phagy ribophagy
 selective autophagy chaperone mediated microautophagy
 macroautophagy phagophore isolation membrane omegasome
 ATG ULK1 VPS34 Beclin LC3 GABARAP p62 SQSTM1 NBR1
 OPTN NDP52 TAX1BP1 cargo receptors FYCO1 ATG9
 WIPI2 DFCP1 LIR motifs ATG8 ATG12 ATG5 ATG16L1
 conjugation systems E1 E2 E3 enzymes ATG7 ATG10
 ATG3 ATG4 proteases delipidation deconjugation
 aggrephagy lysophagy xenophagy virophagy zymophagy
 lipophagy glycophagy ferritinophagy mitophagy PINK1
 Parkin ubiquitin phosphorylation OMM outer membrane
 TIM TOM import receptors presequence MPP MPP
 peptidases oxidative folding Mia40 Erv1 disulfide
 isomerase PDI ERp57 calnexin cycle glucosidases
 mannosidases EDEM OS-9 XTP3-B SEL1L HRD1 gp78
 RMA1 TEB4 MARCH6 membrane extraction Cdc48 p97
 VCP cofactors UFD1 NPL4 UBX DUBs ataxin-3
 proteasome 19S 20S subunits PSMA PSMB immunoproteasome
 thymoproteasome spermatoproteasome assembly chaperones
 ECM29 PSME4 11S REG PAN ATPases Rpt Rpn ubiquitin
 chains K48 K63 K11 M1 linear mixed branched
 linkage selective receptors DUBs deubiquitinating
 enzymes USPs UCHs OTUs MJD Josephins JAMM
 metalloproteases JAB1 MPN MOV34 deneddylation
 SENPs sentrinization SUMOylation desumoylation
 ISGylation UCRP interferon stimulated gene product
 UFM1 Ufmylation FAT10 FATylation neddylation NEDD8
 APPBP1 UBA3 NAE MLN4924 pevonedistat inhibitors
 autoinhibitory mechanisms E3 ligases HECT RING U-box
 RBR PHD UBR SOCS box VHL CUL2 elongin BC box
 substrate recognition F-box WD40 leucine rich repeats
 LRR Kelch DCAF DDB1 DDB2 CSA CSB XPC XPE UV-DDB
 nucleotide excision repair NER GG-NER TC-NER global
 genome transcription coupled Cockayne xeroderma
 pigmentosum XP variant POLH iota translesion synthesis
 TLS Rev1 Y family polymerases kappa eta DinB
 somatic hyperactivation SHM AID activation induced
 cytidine deaminase UNG MSH2 MSH6 error prone
 mismatch repair MMR MutS MutL PMS2 MLH1 MSH2
 epigenetic maintenance methylation DNMT CpG islands
 shores shelves hydroxymethylation TET ALKBH JmjC
 demethylases histone modifications H3K4 H3K9 H3K27
 H3K36 H3K79 H4K20 methylation acetylation writers
 erasers readers bromodomains chromodomains PHD
 Tudor MBT PWWP WD40 YEATS BRD BD domains super
 elongation complex SEC P-TEFb CDK9 Cyclin T1 AFF4
 ENL AFF1 AF9 ELL2 RNA Pol II CTD phosphorylation
 serine 2 5 kinases CDK7 CDK9 phosphatases Ssu72
 PP1 PP2A termination torpedo rat1 Xrn2 allosteric
 cotranscriptional splicing U1 U2 U4 U5 U6 snRNPs
 spliceosome assembly A B C complexes activation
 branch point lariat bulge SF3b SF3a U2AF65 U2AF35
 SR proteins hnRNPs alternative splicing exons
 introns exon skipping inclusion PSI percent spliced
 in retention mutually exclusive cassette alternative
 5' 3' splice sites cryptic pseudoexons PTB hnRNP A1
 SRp20 ASF SF2 SC35 Tra2 transformer SRm160 SRm300
 snurps macromolecular machines ribozymes riboswitches
 self-splicing group I II introns tRNA rRNA mRNA
 maturation processing modification editing A-to-I
 C-to-U pseudouridylation 2'-O-methylation guide snoRNPs
 Cajal bodies SMN gems nuclear speckles paraspeckles
 PML bodies nuclear pores NPC importins exportins Ran
 GTPase gradient NES NLS cargo adaptors transportin
 Kap beta karyopherins FG repeats NUPs basket luminal
 membrane ring complex cytoplasmic filaments nucleoporins
 phase separation biomolecular condensates LLPS droplets
 scaffolds clients multivalency stickers spacers
 RNA binding proteins intrinsically disordered regions
 IDRs prion like domains low complexity LC sequences
 FG repeats SH3 WW PDZ interactions allosteric fuzzy
 dynamic liquid gel glass transitions aging Ostwald
 ripening coalescence fusion fission droplet
 microtubules actin septins septation""".split()

# Remove empty strings and duplicates, preserving order
seen = set()
unique_words = []
for w in WORDS:
    if w and w not in seen:
        seen.add(w)
        unique_words.append(w)

# Seeded random lowercase strings as fuzz-like coverage
rng = random.Random(20261228)
for _ in range(200):
    n = rng.randint(4, 15)
    w = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    if w not in seen:
        seen.add(w)
        unique_words.append(w)


def byte_offsets(word, positions):
    return [len(word[:p].encode("utf-8")) for p in positions]


def expected_breaks(hyph_dict, word):
    raw = [int(p) for p in hyph_dict.positions(word)]
    filtered = [p for p in raw if p >= LEFT and len(word) - p >= RIGHT]
    return byte_offsets(word, filtered)


def main():
    p = pyphen.Pyphen(lang="en_US")
    entries = []
    for w in unique_words:
        if not w.isalpha():
            continue
        exp = expected_breaks(p.hd, w)
        entries.append((w, exp))

    lines = []
    lines.append("//! GENERATED FILE - do not edit by hand.")
    lines.append("//! Generated by tests/gen_en_us_vectors.py using pyphen 0.19.0")
    lines.append("//! (libhyphen's authoritative Python port, same LibreOffice en-US")
    lines.append("//! pattern base as gecko-dev's hyph_en_US.dic). Raw pattern positions")
    lines.append("//! from pyphen are filtered here with the .dic header limits")
    lines.append("//! LEFTHYPHENMIN=2 / RIGHTHYPHENMIN=3, matching the Rust implementation.")
    lines.append("//! Regenerate: python tests/gen_en_us_vectors.py")
    lines.append("")
    lines.append("use hyphens::dictionary_for;")
    lines.append("")
    lines.append("const MIN_LEFT: usize = 2;")
    lines.append("const MIN_RIGHT: usize = 3;")
    lines.append("")
    lines.append("// (word, expected break byte-offsets)")
    lines.append("const VECTORS: &[(&str, &[usize])] = &[")
    for w, exp in entries:
        exp_str = ", ".join(str(x) for x in exp)
        lines.append(f'    ({w!r}, &[{exp_str}]),'.replace("'", '"'))
    lines.append("];")
    lines.append("")
    lines.append(
        """
#[test]
fn matches_pyphen_on_all_vectors() {
    let dict = dictionary_for("en-US").expect("en-US dictionary must be embedded");
    for (word, expected) in VECTORS {
        assert_eq!(
            dict.hyphenate(word),
            expected.to_vec(),
            "word: {word}"
        );
    }
}

#[test]
fn offsets_are_ascending_char_boundaries_within_word() {
    let dict = dictionary_for("en-US").unwrap();
    for (word, _) in VECTORS {
        let offsets = dict.hyphenate(word);
        let mut prev = 0;
        for &off in &offsets {
            assert!(off > prev, "offsets not ascending for {word}: {offsets:?}");
            assert!(off < word.len(), "offset out of bounds for {word}");
            assert!(word.is_char_boundary(off), "offset not on char boundary for {word}");
            prev = off;
        }
    }
}

#[test]
fn offsets_respect_min_left_and_min_right() {
    let dict = dictionary_for("en-US").unwrap();
    for (word, _) in VECTORS {
        let total = word.chars().count();
        for &off in &dict.hyphenate(word) {
            let left = word[..off].chars().count();
            let right = total - left;
            assert!(left >= MIN_LEFT, "left={left} < {MIN_LEFT} for {word} at {off}");
            assert!(right >= MIN_RIGHT, "right={right} < {MIN_RIGHT} for {word} at {off}");
        }
    }
}

#[test]
fn uppercase_input_gives_same_breaks() {
    let dict = dictionary_for("en-US").unwrap();
    for (word, expected) in VECTORS {
        // Only ASCII alphabetic words: uppercase must not change byte length.
        if word.bytes().all(|b| b.is_ascii_lowercase()) {
            assert_eq!(
                dict.hyphenate(&word.to_uppercase()),
                expected.to_vec(),
                "uppercase of {word}"
            );
        }
    }
}

#[test]
fn hyphenation_is_deterministic() {
    let dict = dictionary_for("en-US").unwrap();
    for (word, _) in VECTORS {
        assert_eq!(dict.hyphenate(word), dict.hyphenate(word), "word: {word}");
    }
}
""".strip()
    )
    lines.append("")

    out = "\n".join(lines)
    with open("tests/en_us_vectors.rs", "w", encoding="utf-8") as f:
        f.write(out)
    print(f"wrote tests/en_us_vectors.rs with {len(entries)} vectors")


if __name__ == "__main__":
    main()
