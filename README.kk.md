# IonDES 🧪

[English](README.md) | [Qazaqşa](README.kk.md)

Tereñ evtektikalyq erıtkışter (TEE) negızınde litiy-ion jäne natriy-ion batareyalary üşın elektrolit retınde zertteu maqsatynda GP-men jedeldetudı jäne OpenMM/OpenFF-tı qoldanatyn molekularlyq dinamika konveyerı.

## Mazmūny

- 🧬 [Anyqtama](#-anyqtama)
- ⚠️ [Joba märtebesı](#️-joba-märtebesı)
- ✨ [Mümkındıkter](#-mümkındıkter)
- 🛠️ [Aldyn ala talaptar](#️-aldyn-ala-talaptar)
- 📥 [Ornatu](#-ornatu)
- ☁️ [Google Colab](#️-google-colab)
- 🚀 [Tez arada bastau](#-tez-arada-bastau)
- 🎮 [PJİ pärmenderdıñ anyqtamasy](#-pji̇-pärmenderdıñ-anyqtamasy)
- 📖 [Jalauşalardyñ Anyqtamasy](#-jalauşalardyñ-anyqtamasy)
- 🔄 [Konveyer](#-konveyer)
- 🔬 [Zertteletın jüyeler](#-zertteletın-jüyeler)
- 📁 [Joba qūrylymy](#-joba-qūrylymy)
- 🧩 [Jaña konfiguraçiyalardy jasau](#-jaña-konfiguraçiyalardy-jasau)
- ⚙️ [Konfiguraçiyalyq faildar](#️-konfiguraçiyalyq-faildar)
- 📄 [Fail formattary](#-fail-formattary)
- 🧠 [Simülaçiya ädıstemesı](#-simülaçiya-ädıstemesı)
- ⚖️ [Liçenziya](#️-liçenziya)
- 📚 [Ädebietter tızımı](#-ädebietter-tızımı)

## 🧬 Anyqtama

Būl joba GP-men üdetılgen molekularlyq dinamika (MD) simülaçiyalary arqyly litiy-ion jäne natriy-ion batareyalary üşın elektrolit retınde tereñ evtektikalyq erıtkışterdıñ qasietterın zertteydı.
Teoriya men teñdeuler üşın [theory.kk.md](theory.kk.md) failyn qarap şyğyñyz.

## ⚠️ Joba märtebesı

> **Bastapqy kezeñdegı zertteu bağdarlamasy:** Būl joba qazırgı uaqytta belsendı türde damytylyp jatyr. Negızgı simülaçiya jäne taldau jüiesı täjıribelık derektermen nemese ğylymi mändermen älı tolyğymen tekserılgen joq.

API, konfiguraçiya qūrylymy, fail formattary jäne PJI özgeruı mümkın. Nätijelerdı tek zertteu jäne oqu maqsatynda qoldanyñyz; qateler tabylsa nemese ūsynystaryñyz bolsa, **GitHub Issues** arqyly habarlañyz.

## ✨ Mümkındıkter

- CUDA kömegımen jäne GP-men üdetılgen MD simülaçiyalary
- $Li^+$ jäne $Na^+$ TEE elektrolit jüyelerıne qoldau
- Avtomattandyrylğan dayindau → simülaçiya → taldau → grafik konveyerı
- NPT jäne NVT ansamblderı
- RÜF-ny, OKY-ny, ötkızgıştıktı, jäne tūtqyrlyqty taldau
- JSON negızınde konfiguraçiyalauğa bolatyn jüyeler
- OpenMM/OpenFF integraçiyasy

## 🛠️ Aldyn ala talaptar

- WSL2 (Windows qoldanuşylaryna arnalğan)
- Micromamba/Conda ortany qadağalau üşın
- Qūrylymdy dayindau üşın Packmol
- Python kıtaphanalary: OpenMM, OpenFF, NumPy, Pandas, Matplotlib, tağy basqa. (tolyq tızım üşın `environment.yml` failyn qarap şyğyñyz)

## 📥 Ornatu

Osy joba ortany basqaru üşın Micromamba/Conda-ny ärı WSL2(Windows paidalanuşylar üşın)-dy talap etedı.
1. Repozitoriydı köşırıp alyñyz:

```bash
git clone https://github.com/prokillweb/md-alk-ion-des.git
cd md-alk-ion-des
```

2. Micromamba kömegımen ortany qūru jäne belsendıru:

```bash
micromamba env create -f environment.yml
micromamba activate md-env
```

## 🚀 Tez arada bastau

**Eskertu**: Tömendegı pärmender susyz DMA-LiTFSI jüyesıne arnalğan. 

Simülaçiyalardy ärtürlı TEE jüyelerı üşın jürgızu üşın sız `mixtures/dma/dry/li_config.json` fail jolyn basqa konfiguraçiyalyq failymen almastyra alasyz.

> 🌐 **Tıl nūsqaulyğy** 
> Ädepkı jağdaida PJİ ağylşyn tılınde jūmys ısteidı. Terminal interfeisın, interaktivtı sūrau qadamdaryn jäne anyqtama mäzırlerın qazaq tılıne auystyru üşın `--lang kk` jalauşasyn qosyñyz.
> 
> ```bash
> python main.py --lang kk --help
> python main.py run_all --lang kk --help
> ```

Tolyq konveyerdı (dayindau → simülaçiya → taldau → grafik syzu) bırden jürgızu üşın tömendegı pärmendı qoldanyñyz:
```bash
python main.py run_all --config mixtures/dma/dry/li_config.json --prep_count 1 --sim_count 1
```
Qadamdardy bölek-bölek jürgızu üşın tömendegı pärmenderdı qoldanyñyz:
```bash
# Dayindau qadamy
python main.py prepare --config mixtures/dma/dry/li_config.json --prep_count 1
```
```bash
# Simülaçiya qadamy
python main.py simulate --config mixtures/dma/dry/li_config.json --sim_count 1
```
```bash
# Taldau qadamy
python main.py analyse --config mixtures/dma/dry/li_config.json
```
```bash
# Grafik syzu qadamy
python main.py plot --config mixtures/dma/dry/li_config.json
```
4 qadamnan keyın soñğy qasietterdı alu üşın tömendegı pärmendı jürgıze alasyz:
```bash
# Qorytyndylau qadamy
python main.py finalise --config mixtures/dma/dry/li_config.json
```
Qosymşa türde, eger sız sol jüyenı türlı parametrlermen (mysaly, temperatura) jürgızgıñız kelse `sweep` pärmenın de qoldana alasyz. Aitylğan pärmen `prepare` qadamynan bas tartyp, `simulate`, `analyse`, jäne `plot` qadamdaryn jüyelı türde bırden jürgızedı.
```bash
# Dayindau qadamyn ötkızıp jıberıp, simülaçiya, taldau, jäne grafik syzu qadamdaryn bırden 328K-de jürgızuge bolady
python main.py sweep --config mixtures/dma/dry/li_config.json --sim_count 1 --temp 328
```
Qorytyndylai kele, eger sız jüyenı PyMOL PGİ arqyly vizualdağyñyz kelse, tömendegı pärmendı jürgıze alasyz:
```bash
# Vizualdau qadamy
python main.py visualise --config mixtures/dma/dry/li_config.json --style spheres --bg_colour white
```

## 🎮 PJİ pärmenderdıñ anyqtamasy
Är pärmen `--config` jalauşasy arqyly jüyenıñ konfiguraçiyalyq failyn belgıleuge talap etedı, bıraq är pärmen özınıñ arnaiy parametrlerın jäne jalauşalaryn qajet etedı.

<details>
<summary><b>Pärmenderdı men jalauşalardy köru (Keñeitu üşın basyñyz)</b></summary>

*   **`run_all`**: Tolyq konveyerdı kezekpen jürgızu
    *   *Mındettı:* `--config`, `--prep_count`, `--sim_count`
    *   *Qosymşa:* Simülaçiyanyñ ärbır basyp jazu jalauşasy
*   **`sweep`**: Ärtürlı simülaçiya parametrlerımen (mysaly, temperatura, qysym) simülaçiya, taldau jäne grafik syzu qadamdaryn oryndau.
    *   *Mındettı:* `--config`, `--sim_count`
    *   *Qosymşa:* Simülaçiyanyñ ärbır basyp jazu jalauşasy
*   **`prepare`**: Jüyenı molekulalardy dayindau ärı qoraptau arqyly äzırleu.
    *   *Mındettı:* `--config`, `--prep_count`
*   **`simulate`**: MD simülaçiyalaryn jürgızu (NPT men NVT).
    *   *Mındettı:* `--config`, `--sim_count`
    *   *Qosymşa:* Simülaçiyanyñ ärbır basyp jazu jalauşasy
*   **`analyse` / `plot`**: Simülaçiyadan keyın taldau jäne grafikterdı syzu.
    *   *Mındettı:* `--config`
    *   *Qosymşa:* `--rdf_pair`
*   **`finalise`**: Soñğy qasietterge qol jetu
    *   *Mındettı:* `--config`
*   **`visualise`**: PyMOL (Aşyq bastapqy kod) PGİ arqyly jüyeni vizualdau.
    *   *Mındettı:* `--config`
    *   *Qosymşa:* `--style`, `--bg_colour`

</details>

## 📖 Jalauşalardyñ Anyqtamasy
<details>
<summary><b>Jalauşa sipattamalaryn köru (Keñeitu üşın basyñyz)</b></summary>

### Negızgı jalauşa

| Jalauşa | Tip | Sipattama | Ädepkı mänı |
| --- | --- | --- | --- |
| `--config` | `str` | JSON konfiguraçiyasynyñ fail joly | Naqty türde belgıleu qajet |
| `--lang` | `str` | PJİ-nyñ tılı ('en' nemese 'kk') | 'en' |

### Dayindau jalauşasy
*(`run_all` men `prepare` üşın dūrys)*
| Jalauşa | Tip | Sipattama |
| --- | --- | --- |
| `--prep_count` | `int` | Packmol-dyñ kezdeisoq sany üşın äzırleu retı |

### Simülaçiyanyñ basyp jazu jalauşalary
*(`run_all`, `sweep`, pen `simulate` üşın dūrys)*

| Jalauşa | Tip | Sipattama | Ädepkı mänı |
| --- | --- | --- | --- |
| `--npt_steps` | `int` | NPT simülaçiyasynyñ qadam sany | 1.0 * 1e6 |
| `--nvt_steps` | `int` | NVT simülaçiyasynyñ qadam sany | 2.5 * 1e7 |
| `--temp` | `float` | Simülaçiyanyñ temperaturasy [K] | 298.15 |
| `--pres` | `float` | Simülaçiyanyñ qysymy [bar] | 1.0 |
| `--data_freq` | `int` | Mälımet jinau jiılıgı | 10 |
| `--dt` | `float` | Simülaçiyanyñ uaqyt qadamy [ps] | 0.002 |
| `--fric` | `float` | Üıkelıs koeffiçientı / Qaqtyğys jiılıgı [ps⁻¹] | 1.0 |
| `--sim_count` | `int` | NPT kezdeisoq sany üşın simülaçiya retı | Naqty türde belgıleu qajet |

### Taldau & Grafik jalauşalary
*(`analyse` men `plot` üşın dūrys)*

| Jalauşa | Tip | Sipattama | Ädepkı mänı |
| --- | --- | --- | --- |
| `--rdf_pair` | `str` | RÜF-tı esepteu üşın atom jūptaryn belgıleu (mysaly `--rdf_pair LIT TFS:N1`) | None |

### Vizualdau jalauşalary
*(`visualise` üşın dūrys)*

| Jalauşa | Tip | Sipattama | Ädepkı mänı |
| --- | --- | --- | --- |
| `--style` | `str` | 3D körınıs stilın belgıleu (mysaly `--style spheres`) | 'ball-and-stick' |
| `--bg_colour` | `str` | Fon tüsın belgıleu (mysaly `--bg_colour white`) | 'black' |
| `--rdf_pair` | `str` | Atom jūbyn tañdamaly beineleu üşın belgıleu (mysaly `--rdf_pair LIT TFS:N1`) | None |

</details>

## 🔄 Konveyer

### 🧩 1. Dayindyq
TEE qosyndylarynan men iondardan molekularlyq qūrylymdaryn jasap, Packmol arqyly olardy simülaçiya qorabyna qaptau.

### ⚡ 2. Simülaçiya
Jüyenı tepe-teñdık küyıne keltırıp ärı trayektoriyany, kerneu tensoryn jäne ıondyq tok derekterın jinau maqsatynda NPT (tūraqty qysym men temperatura) jäne NVT (tūraqty kölem men temperatura) ansamblderınde MD modeldeulerı jürgızıledı.

### 📊 3. Taldau
NPT/NVT simülaçiyalary alğan aqparatqa negızdelip, är türlı qasıetterdı anyqtau, mysaly:
- Tūtqyrlyqty esepteu üşın kerneu tenzorynyñ komponentterı
- Özdık diffuziya koeffiçientterı üşın OKY
- Ötkızgıştıktı esepteu üşın ion toğynyñ AKF-lary
- Koordinaçiya sanyn taldau üşın RÜF
   
### 📈 4. Grafik syzu
Nätijelerdı vizualizaçiyalau üşın grafikterdı jasap alu:
- Diffuziyany esepteu üşın OKY-dyñ uaqytqa täueldılıgı
- Tūtqyrlyqty esepteu üşın kerneu tenzorynyñ AKF-lary
- Ötkızgıştıktı anyqtau üşın ion toğynyñ AKF-lary
- Koordinaçiya sanyn anyqtau üşın RÜF-nyñ grafikterı

### 🏁 5. Qorytyndylau
Tūtqyrlyqty jäne ötkızgıştıqtı esepteu üşın kerneu tenzorynyñ AKF-sy men ion toğynyñ AKF-syna qatysty aralyqty belgıleu. Soñğy qasietter CSV failyna saqtalady.

### 📽️ 6. Vizualdau
PyMOL arqyly TEE jüyelerınıñ molekularlyq qūrylymdaryn men trayektoriyalaryn vizualdau, är türlı körınıs stilın jäne fon tüsın tañdau mümkındıkterımen bırge.

## 🔬 Zertteletın jüyeler

 | TEE | $Li^+$ ion qūramy | $Na^+$ ion qūramy |
 | --- | --- | --- |
 | DMA | $LiTFSI$ : $N,N-Dimethylacetamide$ = 1:4 | $NaTFSI$ : $N,N-Dimethylacetamide$ = 1:4 |
 | DMPU | $LiTFSI$ : $N,N′-Dimethylpropyleneurea$ = 1:4 | $NaTFSI$ : $N,N′-Dimethylpropyleneurea$ = 1:4 |
 | FNMA | $LiTFSI$ : $N-methyl trifluoroacetamide$ = 1:4 | $NaTFSI$ : $N-methyl trifluoroacetamide$ = 1:4 |
 | TMU | $LiTFSI$ : $N,N,N′,N′-tetramethylurea$ = 1:4 |	 $NaTFSI$ : $N,N,N′,N′-tetramethylurea$ = 1:4 |

ärbır jüye ekı türde zerttelgen  
- `dry/` - Susyz (0% su qūramy)
- `wet/` - Gidrattalğan (x% su qūramy)

Sonymen qatar, ärbır jüyenıñ ädepkı JSON konfiguraçiyalyq faily bar.

## 📁 Joba qūrylymy

```
├── data/    # PDB ärı SDF faildary
│   ├── separate/    # Jeke molekulalardyñ PDB jäne SDF faildary
│   └── mix/    # Qosyndy PDBsı ärı Packmol engızu faily
├── src/    # Negızgı logika
│   ├── preparation/    # Molekulalardy dayindau ärı qaptau
│   ├── simulation/    # MD simülaçiyalary (NPT/NVT)
│   ├── analysis/    # Qasietterdı esepteu 
│   ├── plotting/    # Grafik syzu funkçiyalary
│   └── utils/    # Rastau, bırlıkter, grafikter
├── mixtures/    # Jüyelerdıñ konfiguraçiyalary
│   ├── dma/
│   │   ├── dry/ 
│   │   └── wet/
│   ├── dmpu/
│   │   ├── dry/    
│   │   └── wet/   
│   ├── fnma/
│   │   ├── dry/   
│   │   └── wet/    
│   └── tmu/
│       ├── dry/   
│       └── wet/   
├── tests/    # Testıleu (pytest) 
├── results/    # Şyğaru aqparaty (CSV, DCD, NPZ, PNG)
│   ├── dma/ 
│   │   ├── dry/
│   │   │   ├── files/    # NPZ, DCD, CSV faildary
│   │   │   └── plots/    # PNG grafikterı
│   │   └── wet/  
│   │       ├── files/
│   │       └── plots/           
│   ├── dmpu/
│   │   ├── dry/  
│   │   │   ├── files/
│   │   │   └── plots/
│   │   └── wet/
│   │       ├── files/
│   │       └── plots/   
│   ├── fnma/ 
│   │   ├── dry/  
│   │   │   ├── files/
│   │   │   └── plots/  
│   │   └── wet/ 
│   │       ├── files/
│   │       └── plots/   
│   └── tmu/ 
│       ├── dry/  
│       │   ├── files/
│       │   └── plots/ 
│       └── wet/ 
│           ├── files/
│           └── plots/
├── main.py  
├── locales.py    # Tıl sözdıgı (Ağylşynşa, Qazaqşa)
├── config_builder.py   # JSON konfiguraçiyasyn jasau
├── environment.yml    # Conda/Micromamba ortasy
├── .gitignore
├── CITATIONS.bib    # BibTeX sıltemeler
├── LICENCE    # MIT Liçenziyasy
├── theory.md    # Teoretikalyq negızı men teñdeuler (ağylşynşa)
├── README.md    # Ağylşynşa README
├── theory.kk.md    # Teoretikalyq negızı men teñdeuler (qazaqşa)
└── README.kk.md    # Qazaqşa README
```

## 🧩 Jaña konfiguraçiyalardy jasau

Eger sız jaña jüyenıñ konfiguraçiyasyn qosqyñyz kelse, `config_builder.py` skriptın qoldanyp JSON konfiguraçiyalyq failyn jasap alasyz.
Jalğastyru üşın tömendegı pärmendı oryndañyz:

```python
python config_builder.py
```

Qazaq tılındegı nūsqamen paidalanu üşın tömendegı pärmendı oryndañyz

```python
python config_builder.py --lang kk
```

İnteraktivtı terminal molekularlyq qūramdy anyqtau üderısınde bağyt-bağdar beredı, al ädepkı simülaçiya parametrlerı jäne şyğaru joldary avtomattı türde ornatylady. Sız simülaçiya parametrlerın qajet bolsa `simulate` pärmenın qoldanyp jasalğan JSON failyn özgerte alasyz.

## ⚙️ Konfiguraçiyalyq faildar

Ärbır jüye özınıñ JSON konfiguraçiyalyq failynda osy mälımetterdı saqtaydy:
- molekulalardyñ qūramy,
- simülaçiya parametrlerı,
- şyğaru fail joldary,
- dayindau baptaulary.

### Mysal

```json
{
    "system_name": "li_dma_dry",
    "molecules": [
        {
            "smiles": "[Li+]",
            "mol_name": "li",
            "number": 100,
            "charge": 1
        },
        {
            "smiles": "C(F)(F)(F)S(=O)(=O)[N-]S(=O)(=O)C(F)(F)F",
            "mol_name": "tfsi",
            "number": 100,
            "charge": -1
        },
        {
            "smiles": "CN(C)C(C)=O",
            "mol_name": "dma",
            "number": 400,
            "charge": 0
        }
    ],
    "simulation": {
        "temperature_K": 298.15,
        "pressure_bar": 1.0,
        "dt_ps": 0.002,
        "data_freq": 10,
        "friction_inv_ps": 1.0,
        "npt_steps": 1000000,
        "nvt_steps": 25000000
    }
}
```

## 📄 Fail formattary

### Engızu faildary
- `config.json` ── Jüye konfiguraçiyasy men simülaçiya parametrlerı
- `*.pdb` ── Molekularlyq qūrylym (PDB formaty, qosyndy üşın)
- `*.sdf` ── Molekularlyq qūrylym (SDF formaty, baılanys rettılıkterın anyq belgıleu üşın)

### Şyğaru faildary
- `*.csv` ── NPT simülaçiyalardağy termodinamikalyq mälımet (potençiyal energiyasy, temperaturasy, kölemı) ärı taldau nätijelerı (diffuziya, ötkızgıştık, tūtqyrlyq, tağy basqa)
- `*.dcd` ── Trayektoriya faildary (Är kadrdağy atom koordinattary)
- `*.npz` ── Är kadrdağy kerneu tenzory / İondyq tok
- `*.png` ── Grafikter (OKY, RÜF, tağy basqa)

## 🧠 Simülaçiya ädıstemesı
Molekularlyq dinamika simülaçiyalary OpenMM/OpenFF kömegımen oryndalady
- Merzımdı şegaralyq şarttar (PBC) qoldanylady.
- NPT simülaçiyasy tyğyzdyqty tepe-teñdıru maqsatynda `LangevinIntegrator`-dy jäne `MonteCarloBarostat`-ty qoldanady.
- NVT simülaçiyasy öndırıs mälımetın jinau üşın `NoseHooverIntegrator`-dy qoldanady.
- NPT simülaçiyasy jüyenıñ tyğyzdyğyn tepe-teñdıru ärı tepe-teñdık simülaçiya kölemın alu üşın qajet.
- NVT simülaçiyasy tepe-teñdıkke keltırılgen kölemde traektoriya, kerneu tenzory jäne iondyq tok mälımetterın jinap, transporttyq qasietterdı taldau üşın jürgızıledı.
- GP-men jedeldetu CUDA arqyly qoldaudy taba alady.

## ⚖️ Liçenziya
Osy joba MIT liçenziyasymen liçenziyalanğan. Tolyq aqparat üşın [LICENCE](LICENCE) failyn qarap şyğyñyz

## 📚 Ädebietter tızımı
Eger sız **IonDES** jobasyna nemese osy jūmys üderısıne süienseñız, osy konveyerdıñ jūmysyn qamtamasyz etetın aşyq kodty qūraldar men küş örısterıne sılteme jasauyñyzdy sūraimyz (BibTeX jazbalary [`CITATIONS.bib`](CITATIONS.bib) failynda qoljetımdı):

1. **OpenMM (v8.5.0):** Eastman, P.; Galvelis, R.; Peláez, R. P.; et al. OpenMM 8: Molecular Dynamics Simulation with Machine Learning Potentials. *J. Phys. Chem. B* **2024**, *128*, 109–116. [DOI: 10.1021/acs.jpcb.3c06662](https://doi.org/10.1021/acs.jpcb.3c06662) | Software release: [DOI: 10.5281/zenodo.19136598](https://doi.org/10.5281/zenodo.19136598)
2. **OpenFF Sage Force Field:** Boothroyd, S.; et al. Development and Benchmarking of Open Force Field 2.0.0: The Sage Small Molecule Force Field. *J. Chem. Theory Comput.* **2023**, *19*, 3251–3275. [DOI: 10.1021/acs.jctc.3c00039](https://doi.org/10.1021/acs.jctc.3c00039) | Force field release (Sage 2.3.0): [DOI: 10.5281/zenodo.18228115](https://doi.org/10.5281/zenodo.18228115)
3. **Packmol:** Martínez, L.; Andrade, R.; Birgin, E. G.; Martínez, J. M. PACKMOL: A Package for Building Initial Configurations for Molecular Dynamics Simulations. *J. Comput. Chem.* **2009**, *30*, 2157–2164. [DOI: 10.1002/jcc.21224](https://doi.org/10.1002/jcc.21224)
4. **MDAnalysis (v2.10.0):** Michaud-Agrawal, N.; Denning, E. J.; Woolf, T. B.; Beckstein, O. MDAnalysis: A Toolkit for the Analysis of Molecular Dynamics Simulations. *J. Comput. Chem.* **2011**, *32*, 2319–2327. [DOI: 10.1002/jcc.21787](https://doi.org/10.1002/jcc.21787)
5. **RDKit (v2025.09.5):** RDKit: Open-Source Cheminformatics. [https://rdkit.org](https://rdkit.org) | [DOI: 10.5281/zenodo.591637](https://doi.org/10.5281/zenodo.24569577)
6. **PyMOL (Open-Source v3.1.0):** The PyMOL Molecular Graphics System, Version 3.1.0; Schrödinger, LLC. [https://pymol.org](https://pymol.org)
7. **NumPy:** Harris, C. R.; Millman, K. J.; van der Walt, S. J.; et al. Array Programming with NumPy. *Nature* **2020**, *585*, 357–362. [DOI: 10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
8. **SciPy:** Virtanen, P.; Gommers, R.; Oliphant, T. E.; et al. SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python. *Nat. Methods* **2020**, *17*, 261–272. [DOI: 10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
9. **pandas:** McKinney, W. Data Structures for Statistical Computing in Python. In *Proceedings of the 9th Python in Science Conference*; 2010; pp 56–61. [DOI: 10.25080/Majora-92bf1922-00a](https://doi.org/10.25080/Majora-92bf1922-00a)
10. **Matplotlib:** Hunter, J. D. Matplotlib: A 2D Graphics Environment. *Comput. Sci. Eng.* **2007**, *9*, 90–95. [DOI: 10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)