# Teoretikalyq negızı

[English](theory.md) | [Qazaqşa](theory.kk.md)

## Kerneu tensory

$$
\boldsymbol{\sigma} =
\begin{bmatrix}
\sigma_{xx} & \sigma_{xy} & \sigma_{xz} \\
\sigma_{yx} & \sigma_{yy} & \sigma_{yz} \\
\sigma_{zx} & \sigma_{zy} & \sigma_{zz}
\end{bmatrix}
$$

mūndağy:

- $\sigma_{xx}, \sigma_{yy}, \sigma_{zz}$ — kerneu tensorynyñ qalypty qūrauşylary
- $\sigma_{xy}, \sigma_{xz}, \sigma_{yz}, \sigma_{yx}, \sigma_{zx}, \sigma_{zy}$ — kerneu tensorynyñ yğysu qūrauşylary

### Kinetikalyq üles

$$\boldsymbol{\sigma}_{\mathrm{kinetikalyq}} = \frac{1}{V}\sum_{i=1}^{N} m_i \mathbf{v}_i \otimes \mathbf{v}_i$$

mūndağy:

- $V$ — jüie kölemı
- $m_i$ — $i$-bölşektıñ massasy
- $\mathbf{v}_i$ — $i$-bölşektıñ jyldamdyğy

### Virialdyq üles

$$\boldsymbol{\sigma}_{\mathrm{virialdyq}} = \frac{1}{V}\sum_{i=1}^{N}\mathbf{r}_i \otimes \mathbf{F}_i$$

mūndağy:

- $\mathbf{r}_i$ — $i$-bölşektıñ ornalasu vektory
- $\mathbf{F}_i$ — $i$-bölşekke äser etetın qorytqy küş

### Qoldanysy

Grın-Kubo ädısımen tūtqyrlyqty esepteu.

## Ortaşa Kvadrattyq Yğysu jäne Özdık Diffuzia Koeffiçientı

$$\mathrm{OKY}(t) = \left\langle\frac{1}{N}\sum_{i=1}^{N}\left|\mathbf{r}_i(t)-\mathbf{r}_i(t_0)\right|^2\right\rangle$$

mūndağy:
- $N$ — ortaşalanatyn bölşekter sany
- $\mathbf{r}_i(t)$ — $t$ uaqytyndağy $i$-bölşektıñ ornalasu vektory
- $\mathbf{r}_i(t_0)$ — $t_0$ uaqytyndağy $i$-bölşektıñ ornalasu vektory

$$D = \frac{1}{2d}\lim_{t \to \infty}\frac{d}{dt}\mathrm{OKY}(t)$$

mūndağy:
- $D$ — özdık diffuzia koeffiçientı	
- $d$ — jüye ölşemdılıgı (mysaly, üş ölşemdı jüye üşın $d=3$)

### Nazar audaryñyz: 

OKY-dy (ortaşa kvadrattyq yğysudy) eseptemes būryn, bölşekterdıñ naqty yğysuyn ölşeudı qamtamasyz etu üşın periodtyq şegaralyq şarttardy eskere otyryp, traektoriany **tarqatu** kerek.

### Qoldanysy

Nernst-Eınşteın iondyq ötkızgıştığı üşın özdık diffuzia koeffiçientterın esepteu.

## İondyq ötkızgıştık pen Heiven qatynasy

### Nernst-Eınşteın ötkızgıştıgı

$$\sigma_{\mathrm{NE}} = \frac{e^2}{V k_B T}\sum_{i=1}^{N} z_i^2 D_i N_i$$

mūndağy:

- $e$ — elementarlyq zariyad
- $V$ — jüie kölemı
- $k_B$ — Bolsman tūraqtysy
- $T$ — temperatura
- $z_i$ — $i$-ion türınıñ zariyad sany (proton zariyad bırlıgınde)
- $D_i$ — $i$-ion türınıñ özdık diffuzia koeffiçientı
- $N_i$ — jüyedegı $i$-türıne jatatyn iondar sany

### Grın-Kubo ötkızgıştıgı

$$\sigma_{\mathrm{GK}} = \frac{1}{3 V k_B T}\int_0^\infty\left\langle\mathbf{J}(t) \cdot \mathbf{J}(0)\right\rangle dt$$

mūndağy:

- $\mathbf{J}(t)$ — $t$ uaqytyndağy jalpy iondyq tok, ol:

$$\mathbf{J}(t) = \sum_{i=1}^{N} q_i \mathbf{v}_i(t)$$

mūndağy:

- $q_i$ — $i$-ion türınıñ zariyady (Kulon)
- $\mathbf{v}_i(t)$ — $t$ uaqytyndağy $i$-ionnyñ jyldamdyğy

Negızı, Grın-Kubo integraly şektelgen uaqyt korreliyaçiya aralyğynda anyqtalady.

### Heıven qatynasy

Heıven qatynasy ion-iondyq korreliyaçiyalar jäne olardañ idealdy täuelsız iondyq qozğalystan auytquylary turaly mälımet beredı.

$$H_r = \frac{\sigma_{\mathrm{NE}}}{\sigma_{\mathrm{GK}}}$$

mūndağy:

- $\sigma_{\mathrm{GK}}$ — Grın-Kubo ädısımen anyqtalğan élektrolittık ötkızgıştık
- $\sigma_{\mathrm{NE}}$ — Nernst-Eınşteın ädısımen anyqtalğan élektrolittık ötkızgıştık	

## Tūtqyrlyq

### Grın-Kubo tūtqyrlyğy

$$\eta = \frac{V}{k_B T}\int_0^\infty\left\langle P_{\alpha\beta}(t) P_{\alpha\beta}(0)\right\rangle dt$$

mūndağy:

- $V$ — jüie kölemı
- $k_B$ — Bolsman tūraqtysy
- $T$ — temperatura
- $P_{\alpha\beta}(t)$ — $t$ uaqytyndağy kerneu tensorynyñ diagonalqy emes qūrauşysy (mysaly, $P_{xy}(t)$, $P_{xz}(t)$ nemese $P_{yz}(t)$)

$P_{\alpha\beta}$ diagonalqy emes qūrauşylary $\boldsymbol{\sigma}$ kerneu tensorynyñ yğysu qūrauşylaryna säikes keledı.

Negızı, Grın-Kubo integraly şektelgen uaqyt korreliyaçiya aralyğynda anyqtalady.

### Qoldanysy

Kerneu tensorynyñ diagonalqy emes qūrauşylarynyñ avtokorreliyaçiyalyq funkçiyasyn ıntegraldau arqyly Grın-Kubo ädısımen tūtqyrlyqty esepteu.

## Koordinaçiyalyq san

$$\mathrm{KS} = \int_0^{r_c} 4\pi r^2 g(r) \rho dr$$

mūndağy:

- $r_c$ — radialdy ülestırım funkçiyasynyñ bırınşı minimum qaşyqtyğy
- $g(r)$ — tyğyzdyqtyñ ortaşa mänmen salystyrğanda negızgı bölşekten qaşyqtagan saiyn özgeruın sipattaityn radialdy ülestırım funkçiyasy
- $\rho$ — jüyedegı bölşekterdıñ sandyq tyğyzdyğy ($N/V$ dep anyqtalady, mūndağy $N$ — bölşekter sany, $V$ — jüye kölemı)

### Qoldanysy

TEE (tereñ evtektikalyq erıtkışter) élektrolitterındegı solvattanu qūrylymy men iondyq jūptasudy tūsınu üşın erıtkış molekulalaryna qatysty litiy jäne natriy iondarynyñ koordinaçialyq sanyn esepteu.

## Tasymaldau sany

### Nernst-Eınşteın tasymaldau sany

$$t_i = \frac{{z_i}^2 D_i N_i}{\sum_{j=1}^{M} {z_j}^2 D_j N_j}$$

mūndağy:

- $t_i$ — $i$-ion türınıñ tasymaldau sany
- $z_i$ — $i$-ion türınıñ zariyad sany
- $D_i$ — $i$-ion türınıñ özdık diffuzia koeffiçientı
- $N_i$ — jüyedegı $i$-түріне jatatyn iondar sany
- $M$ — jüyedegı ion түрlerınıñ jalpy sany

## Viner-Hınçın teoremasy

Viner-Hınçın teoremasy boiynşa staçionarlyq kezdeisoq üderıstıñ quat spektrlyq tyğyzdyğy (QST) onyñ avtokorreliyaçiyalyq funkçiyasynyñ Furie türlendıruı retınde anyqtalady. 

$$S(\omega) = \int_{-\infty}^{\infty} R(\tau) e^{-i \omega \tau} d\tau$$

mūndağy:

- $S(\omega)$ — $\omega$ būryştyq jiılıgındegı quat spektrlyq tyğyzdyğy
- $R(\tau)$ — $\tau$ uaqyt yğysuyndağy avtokorreliyaçiyalyq funkçiyasy

Negızı, staçionarlyq üderıs üşın quat spektrlyq tyğyzdyğy şektelgen uaqyt qatary Furie türlendıruınıñ modulınıñ kvadraty retınde tabylady. Matematikalyq tūrğydan būl osylai esepteledı:

$$S(\omega) = |\mathcal{F}\{x(t)\}|^2$$

mūndağy:

- $x(t)$ — bastapqy uaqyt qatarynyñ mälımetterı
- $\mathcal{F}\{x(t)\}$ — $x(t)$ funkçiyasynyñ Furie türlendıruı

Berılgen täsıl avtokorreliyaçiyalyq funkçiyany quat spektrlyq tyğyzdyğyna kerı Furie türlendıruın jürgızu arqyly esepteuge, al onyñ özın Jyldam Furie Türlendıruı (JFT) algoritmderınıñ kömegımen tiımdı türde anyqtauğa mümkındık beredı.

$$R(\tau) = \mathcal{F}^{-1}\{S(\omega)\}$$

mūndağy:

- $R(\tau)$ — $\tau$ uaqyt yğysuyndağy avtokorreliyaçiyalyq funkçiyasy
- $\mathcal{F}^{-1}\{S(\omega)\}$ — $S(\omega)$ quat spektrlyq tyğyzdyğynyñ kerı Furie türlendıruı

### Qoldanysy

Viner-Hınçın teoremasynyñ kömegımen kerneu tensory qūrauşylarynyñ jäne iondyq tok tyğyzdyğynyñ avtokorreliyaçiyalyq funkçiyalaryn tiımdı türde anyqtauğa bolady, būl Grın-Kubo ädısımen tūtqyrlyqty jäne ötkızgıştıkterdı jyldam esepteuge mümkındık beredı.
