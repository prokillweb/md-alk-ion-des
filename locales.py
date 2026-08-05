"""The script for programme languages (EN and KK)"""
from textwrap import dedent

langs_dict = {
    "en": {
        "epilogue": dedent("""
            Acronyms used: RDF = Radial Distribution Function
            ACF = Autocorrelation Function MSD = Mean Squared Displacement
            GK = Green-Kubo NE = Nernst-Einstein
        """).strip(),
        "main_desc": "The central interface for running the programme",
        "config_help": "Path to the JSON configuration file for the system",
        "prep_count_help": "Number of preparation run for packmol random seed",
        "sim_count_help": "Number of simulation runs for NPT random seed",
        "rdf_pair_help": "Specify the atom pair for RDF calculation (e.g., `--rdf_pair LIT TFS:N1`)",
        "style_help": "Specify the 3D view style (e.g., `--style spheres`)",
        "bg_colour_help": "Specify the background colour (e.g., `--bg_colour white`)",
        "commands": {
            "run_all": "Run the full pipeline sequentially",
            "sweep": "Run the simulation, analysis, and plotting steps with different simulation parameters e.g., temperature, pressure, etc",
            "prepare": "Prepare the system by creating and packing molecules",
            "simulate": "Run MD simulations (NPT and NVT)",
            "analyse": "Post-simulation property calculations",
            "plot": "Post-simulation plotting",
            "finalise": "Acquire final properties",
            "visualise": "Visualise the system via PyMOL with PDB and DCD"
        },
        "sim_args": {
            "npt_steps": "Number of NPT simulation steps (default value: 1000000)",
            "nvt_steps": "Number of NVT simulation steps (default value: 25000000)",
            "temp": "Simulation temperature [K] (default value: 298.15)",
            "pres": "Simulation pressure [bar] (default value: 1.0)",
            "fric": "Friction coefficient / Collision frequency [ps⁻¹] (default value: 1.0)",
            "dt": "Simulation time step [ps] (default value: 0.002)",
            "data_freq": "Frequency of data collection (default value: 10)"
        },
        "ui": {
            "prompt": "ALL PLOTS GENERATED! Please inspect your results directory.",
            "prompt_visco_st": "Input the start fraction for viscosity: ",
            "prompt_visco_end": "Input the end fraction for viscosity: ",
            "prompt_conduc_st": "Input the start fraction for conductivity: ",
            "prompt_conduc_end": "Input the end fraction for conductivity: "
        },
        "builder": {
            "question": "Enter the number of unique components: ",
            "smiles": "The SMILES string (str)",
            "number": "The number of species (int)",
            "charge": "The charge (proton units) (int)",
            "name": "The molecule name (str)",
            "resname": "Unique resname (str)",
            "feedback": "Molecules are valid!",
            "solvent": "Enter the solvent name: "
        }
    },
    "kk": {
        "epilogue": dedent("""
            Qoldanylğan akronimder: RDF = Radialdy Ülestırım Funkçiyasy
            ACF = Avtokorreliyaçiyalyq Funkçiya MSD = Ortaşa Kvadrattyq Yğysu
            GK = Grin-Kubo NE = Nernst-Einştein
        """).strip(),
        "main_desc": "Bağdarlamany jürgızuge arnalğan ortalyq interfeisı",
        "config_help": "JSON konfiguraçiyasynyñ fail joly",
        "prep_count_help": "Packmol-dyñ kezdeisoq sany üşın äzırleu retı",
        "sim_count_help": "NPT kezdeisoq sany üşın simülaçiya retı",
        "rdf_pair_help": "RÜF-tı esepteu üşın atom jūptaryn belgıleu (mysaly `--rdf_pair LIT TFS:N1`)",
        "style_help": "3D körınıs stilın belgıleu (mysaly `--style spheres`)",
        "bg_colour_help": "Fon tüsın belgıleu (mysaly `--bg_colour white`)",
        "commands": {
            "run_all": "Tolyq konveyerdı kezekpen jürgızu",
            "sweep": "Ärtürlı simülaçiya parametrlerımen mysaly, temperatura, qysym simülaçiya, taldau jäne grafik syzu qadamdaryn oryndau",
            "prepare": "Jüyenı molekulalardy dayindau ärı qoraptau arqyly äzırleu",
            "simulate": "MD simülaçiyalaryn jürgızu (NPT men NVT)",
            "analyse": "Simülaçiyadan keyın qasietterdı esepteu",
            "plot": "Simülaçiyadan keyın grafikterdı syzu",
            "finalise": "Soñğy qasietterge qol jetu",
            "visualise": "Jüyenı PDB men DCD arqyly PyMOL-men vizualdau"
        },
        "sim_args": {
            "npt_steps": "NPT simülaçiyasynyñ qadam sany (ädepkı mänı: 1000000)",
            "nvt_steps": "NVT simülaçiyasynyñ qadam sany (ädepkı mänı: 25000000)",
            "temp": "Simülaçiyanyñ temperaturasy [K] (ädepkı mänı: 298.15)",
            "pres": "Simülaçiyanyñ qysymy [bar] (ädepkı mänı: 1.0)",
            "fric": "Üıkelıs koeffiçientı / Qaqtyğys jiılıgı [ps⁻¹] (ädepkı mänı: 1.0)",
            "dt": "Simülaçiyanyñ uaqyt qadamy [ps] (ädepkı mänı: 0.002)",
            "data_freq": "Mälımet jinau jiılıgı (ädepkı mänı: 10)"
        },
        "ui": {
            "prompt": "BARLYQ GRAFIKTER JASALDY! Nätijeler katalogyn tekserıñızşı.",
            "prompt_visco_st": "Tūtqyrlyq üşın bastapqy ülestı engızıñız: ",
            "prompt_visco_end": "Tūtqyrlyq üşın soñğy ülestı engızıñız: ",
            "prompt_conduc_st": "Ötkızgıştık üşın bastapqy ülestı engızıñız: ",
            "prompt_conduc_end": "Ötkızgıştık üşın soñğy ülestı engızıñız: "
        },
        "builder": {
            "question": "Bıregei qūramdastar sanyn engızıñız: ",
            "smiles": "SMILES joly (str)",
            "number": "Bölşekterdıñ sany (int)",
            "charge": "Zaryad (proton bırlıgı) (int)",
            "name": "Molekulanyñ atauy (str)",
            "resname": "Erekşe qaldyq atauy (str)",
            "feedback": "Molekulalar jaramdy!",
            "solvent": "Erıtkış atauyn engızıñız: "
        }
    }
}
