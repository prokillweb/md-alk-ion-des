# IonDES 🧪

[English](README.md) | [Qazaqşa](README.kk.md)

Tereñ evtektikalyq erıtkışter (TEE) negızınde litiy-ion jäne natriy-ion batareyalary üşın elektrolit retınde zertteu maqsatynda GP-men jedeldetudı jäne OpenMM/OpenFF-tı qoldanatyn molekularlyq dinamika konveyerı.

## Mazmūny

- 🧬 [Anyqtama](#-anyqtama)
- ✨ [Mümkındıkter](#-mümkındıkter)
- 🚧 [Joba märtebesı](#-joba-märtebesı)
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

## 🧬 Anyqtama

Būl joba GP-men üdetılgen molekularlyq dinamika (MD) simülaçiyalary arqyly litiy-ion jäne natriy-ion batareyalary üşın elektrolit retınde tereñ evtektikalyq erıtkışterdıñ qasietterın zertteydı.

## ✨ Mümkındıkter

- CUDA kömegımen jäne GP-men üdetılgen MD simülaçiyalary
- $Li^+$ jäne $Na^+$ TEE elektrolit jüyelerıne qoldau
- Avtomattandyrylğan dayindau → simülaçiya → taldau → grafik konveyerı
- NPT jäne NVT ansamblderı
- RÜF-ny, OKY-ny, ötkızgıştıktı, jäne tūtqyrlyqty taldau
- JSON negızınde konfiguraçiyalauğa bolatyn jüyeler
- OpenMM/OpenFF integraçiyasy

## 🚧 Joba märtebesı

Osy joba belsendı damu kezınde tūr.
API-lar, fail formattary jäne jūmys üderısı özgertıluı mümkın.

## 🛠️ Aldyn ala talaptar

- WSL2 (Windows qoldanuşylaryna arnalğan)
- Micromamba/Conda ortany qadağalau üşın
- Qūrylymdy dayindau üşın Packmol
- Python kıtaphanalary: OpenMM, OpenFF, NumPy, Pandas, Matplotlib, tağy basqa. (tolyq tızım üşın `environment.yml` jäne `requirements.txt` faildaryn qarap şyğyñyz)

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

## ☁️ Google Colab

Eger özıñızde GP bolmasa onda sız osy repozitoriydı Google Colab-tyñ tegın T4 GPU-ynda ıske qosa alasyz.

Ekı ädıspen jalğastyruğa bolady:

### Google Drive arqyly ıske qosu (Ūsynylğan)
Būl ädıs barlyq jasalğan aqparatty bırjola saqtau üşın Google Drive (`MyDrive`) qoimasyn virtualdy mäşınege tırkeidı.

#### 1. Oryndau ortasyn baptau
* Colab bloknotyn aşyñyz
* **Runtime** (Oryndau Ortasy) > **Change runtime type** (Oryndau ortasynyñ türın özgertu) mäzırıne ötıñız
* Hardware Accelerator (Apparattyq üdetkış) bölımınen **T4 GPU** tañdap **Save** (Saqtau) batyrmasyn basyñyz

#### 2. GP üdetıluın rastañyz
CUDA draiverınıñ belsendılıgın astyndağy pärmendı jürgızu arqyly rastañyz:
```bash
!nvidia-smi
```

#### 3. Google Drive-ty ornatu
Özıñızdıñ virtualdy mäşınenı özıñızdıñ jeke Google Drive jadysymen bailanystyryñyz:
```python
from google.colab import drive
drive.mount("/content/drive")
```

#### 4. Repozitoriydı klondañyz jäne oğan ötıñız
Jūmys nätijelerıñız saqtalu üşın kod bazasyn tıkelei Drive katalogyna klondañyz.
```bash
%cd /content/drive/MyDrive/
!git clone https://github.com/prokillweb/md-alk-ion-des.git
%cd md-alk-ion-des
```

#### 5. condacolab-ty iniçiyaldañyz
Belsendı Colab sessiyasyna Mamba jäne Conda pakettık menedjerlerın jükteñız:
```bash
!pip install -q condacolab
```
```python
import condacolab
condacolab.install()
```
*Nazar audaryñyz: Osy qadamnan keyın Colab avtomatty türde qaita qosylady. Būl qalypty jağdai.*

#### 6. Ortany ornatu
```bash
!mamba env update -n base -f environment.yml
```

### Uaqytşa jad arqyly ıske qosu (Jyldam ornatu, nätijeler saqtalmaidy)
Eger kodty tez teksergıñız kelse nemese qysqa tapsyrmany oryndau qajet bolsa osy ädıstı qoldanyñyz. Colab sessiyasy ayaqtalğan kezde kez kelgen faildar bırjola öşırıledı.

#### 1. Oryndau ortasyn baptau
* Colab bloknotyn aşyñyz
* **Runtime** (Oryndau Ortasy) > **Change runtime type** (Oryndau ortasynyñ türın özgertu) mäzırıne ötıñız
* Hardware Accelerator (Apparattyq üdetkış) bölımınen **T4 GPU** tañdap **Save** (Saqtau) batyrmasyn basyñyz

#### 2. Repozitoriydı klondañyz jäne oğan ötıñız
Uaqytşa Colab sessiyasyna Mamba jäne Conda pakettık menedjerlerın jükteñız:
```bash
!git clone https://github.com/prokillweb/md-alk-ion-des.git
%cd md-alk-ion-des
```

#### 3. condacolab-ty iniçiyaldañyz
```bash
!pip install -q condacolab
```
```python
import condacolab
condacolab.install()
```
*Nazar audaryñyz: Osy qadamnan keyın Colab avtomatty türde qaita qosylady. Būl qalypty jağdai.*

#### 4. Ortany ornatu
```bash
!mamba env update -n base -f environment.yml
```

### 📌 Mañyzdy qadam: Jūmys katalogyna ötu
`condacolab` bloknot yadrosyn qaita qosatyndyqtan, Colab sızdıñ belsendı qaltañyzdyñ jolyn joğaltyp alady. Kez kelgen skripterdı oryndamas būryn, tañdalğan ornatu ädısıne bailanysty tömendegı dūrys bağyttau pärmenın **mındettı türde** oryndauyñyz kerek.

**Eger sız 1-nşı ädıstı qoldansañyz (Google Drive):**
```bash
%cd /content/drive/MyDrive/md-alk-ion-des
```

**Eger sız 2-nşı ädıstı qoldansañyz (Uaqytşa jady):**
```bash
%cd /content/md-alk-ion-des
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