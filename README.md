<div align="center">

<img src="assets/voxcalibur.png" width="116" alt="">

# Voxcalibur · Table Ronde

**Dictez dans vos applications Windows, même hors connexion.**

Le moteur et les modèles sont inclus. Appuyez sur **Maj gauche**, parlez, puis appuyez à nouveau pour insérer le texte au curseur.

<img src="docs/media/platform.svg" width="800" alt="Windows 10/11 x64 · Hors ligne · Moteur inclus · Version 1.4.0">

[![Windows validation](https://github.com/jossmair/Voxcalibur/actions/workflows/ci.yml/badge.svg)](https://github.com/jossmair/Voxcalibur/actions/workflows/ci.yml)

<br>

<a href="https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/Voxcalibur-1.4.0-Installation.zip"><img src="docs/media/download-installer.svg" width="340" alt="Télécharger Voxcalibur 1.4.0 — Version installable, environ 1,9 Go"></a> <a href="https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/Voxcalibur-1.4.0-Portable.zip"><img src="docs/media/download-portable.svg" width="340" alt="Télécharger Voxcalibur 1.4.0 — Version portable, environ 1,9 Go"></a>

[Voir la version 1.4.0](https://github.com/jossmair/Voxcalibur/releases/tag/v1.4.0) · [Guide d’utilisation](docs/UTILISATION.md) · [Nouveautés](docs/RELEASE-1.4.0.md)

</div>

---

## Vos idées, directement à l’écran

Placez le curseur là où vous voulez écrire, puis utilisez votre touche de dictée. Voxcalibur transforme votre voix en texte et le colle dans la fenêtre active.

<p align="center">
  <img src="docs/media/interface.png" width="820" alt="Interface réelle de Voxcalibur 1.4.0 : Dictée Locale, dictionnaire, raccourci, nombres, unités, démarrage, langue et accélération GPU.">
</p>

### Une interface à votre mesure

Faites glisser un coin pour redimensionner la fenêtre. Dans **Préférences**, choisissez le français, l’anglais, l’espagnol ou l’italien indépendamment de la langue de dictée. Vous pouvez aussi épingler la fenêtre et régler la lumière du micro.

<p align="center"><img src="docs/media/preferences.png" width="45%" alt="Les quatre langues et les options d’affichage"> <img src="docs/media/about.png" width="49%" alt="À propos de Voxcalibur Table Ronde"></p>

### Votre dictionnaire personnel

Ajoutez un nom propre, une ville ou un terme technique et indiquez ses variantes pour corriger les prochaines dictées.

<p align="center"><img src="docs/media/dictionary.png" width="820" alt="Le dictionnaire de Voxcalibur et ses filtres"></p>

### Un orbe que vous pouvez masquer

Un clic droit sur l’orbe ouvre son menu. Choisissez **Masquer l’orbe** ; l’icône Voxcalibur de la zone de notification permet de le réafficher.

<p align="center"><img src="docs/media/orb-menu.png" width="370" alt="Menu de l’orbe, avec l’option Masquer l’orbe"> <img src="docs/media/shortcut.png" width="380" alt="Sélecteur de la touche de déclenchement"></p>


## Un moteur local. Des réglages utiles.

<table>
<tr>
<td width="33%" valign="top">
<h3>Sur votre ordinateur</h3>
<p>Reconnaissance vocale avec <strong>Parakeet Ultra</strong> et détection de parole Silero. Les distributions complètes fonctionnent <strong>hors ligne</strong>.</p>
</td>
<td width="33%" valign="top">
<h3>CPU ou carte graphique</h3>
<p>Activez le GPU compatible <strong>CUDA ou Vulkan</strong>. Le processeur prend le relais si le chargement accéléré échoue.</p>
</td>
<td width="33%" valign="top">
<h3>À votre façon</h3>
<p>Choisissez votre touche, votre langue et vos préférences. <strong>Vos réglages sont conservés</strong> au prochain lancement.</p>
</td>
</tr>
<tr>
<td valign="top">
<h3>Un dictionnaire personnel</h3>
<p>Ajoutez vos noms propres, villes, produits et termes techniques, avec leurs erreurs habituelles à corriger.</p>
</td>
<td valign="top">
<h3>Des nombres bien écrits</h3>
<p>Par défaut, conservez l’écriture du moteur. Les modes <strong>chiffres, lettres et unités abrégées</strong> restent disponibles sur demande.</p>
</td>
<td valign="top">
<h3>Une présence discrète</h3>
<p>Un orbe indique l’activité et donne accès au menu. Le <strong>microphone reste fermé hors dictée</strong>.</p>
</td>
</tr>
</table>

**Depuis la 1.2.0 :** la case « Dictées courtes sans ponctuation » permet de retirer ou de conserver la ponctuation du moteur sur les dictées de moins de cinq mots.

## Trois gestes pour écrire

<img src="docs/media/how-it-works.svg" width="1152" alt="1. Appuyez puis relâchez Maj gauche. 2. Parlez. 3. Appuyez à nouveau sur Maj gauche : votre texte est collé au curseur.">

**Maj gauche est la touche par défaut.** Vous pouvez la remplacer dans les préférences. Le texte est aussi disponible dans le presse-papiers et le menu permet de récupérer le texte conservé.

## Choisissez votre version

| | **Installable** | **Portable** |
| :-- | :-- | :-- |
| Pour quel usage ? | Installer Voxcalibur sur votre PC | Le lancer depuis un dossier décompressé |
| Premier lancement | `Installer-Voxcalibur.exe` | `Voxcalibur.exe` |
| Moteur et modèles | Inclus | Inclus |
| Suite Ergonatus requise | Non | Non |
| Taille de l’archive | environ 1,9 Go | environ 1,9 Go |
| Téléchargement | [**Version installable**](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/Voxcalibur-1.4.0-Installation.zip) | [**Version portable**](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/Voxcalibur-1.4.0-Portable.zip) |

**Décompressez entièrement l’archive avant de lancer le logiciel.** Pour l’installation, gardez les quatre fichiers ensemble. Pour la version portable, conservez les dossiers `_internal`, `models` et `runtimes` avec l’exécutable. Les préférences restent dans votre profil Windows dans les deux éditions.

**Configuration :** Windows 10/11 x64, microphone autorisé dans Windows ; 16 Go de RAM conseillés. Python n’est pas nécessaire pour les versions compilées.

<details>
<summary><strong>Choisir la langue de dictée</strong></summary>

### Une langue facile à retrouver

<img src="docs/media/languages.png" width="320" alt="Palette Voxcalibur avec recherche et liste des langues disponibles.">

La palette de langues propose une recherche et une navigation au clavier. Parakeet Ultra détecte la langue à partir de l’audio : le sélecteur ne force pas son décodeur. Les corrections françaises sont appliquées lorsque **Français** est sélectionné.

[Consulter le guide détaillé](docs/UTILISATION.md)

</details>

## Une version vérifiée

<img src="docs/media/validation.svg" width="1152" alt="Version 1.3.0 : 294 tests automatisés réussis, transcription réelle CPU/CUDA et installation/désinstallation vérifiées.">

Ces contrôles portent sur la **version 1.3.0**. La précision dépend de la voix, du bruit ambiant et des mots prononcés. Les essais de transcription réels ont été effectués sur CPU et CUDA ; Vulkan est inclus et sélectionné sur les configurations compatibles.

[Validation continue](docs/CI.md) · [Rapports de validation](docs/validation/release.json) · [Empreintes SHA-256](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/SHA256SUMS.txt) · [Historique des versions](https://github.com/jossmair/Voxcalibur/releases)

## Précision : une première mesure publique

**676 enregistrements humains · 332 phrases distinctes · 117 minutes de parole française.** Le split de test FLEURS épinglé a été évalué en entier, sur GPU CUDA, avec les réglages par défaut et un dictionnaire vide. Les mêmes extraits ont été évalués sans bruit ajouté puis avec deux niveaux de bruit blanc, soit **2 028 transcriptions**.

| Condition | WER brut | Ancien défaut 1.1.0 | Défaut 1.2.0 · relecture |
| :-- | --: | --: | --: |
| Audio d’origine | 4.62 % | 5.00 % | 4.62 % |
| Bruit blanc ajouté · 20 dB SNR | 6.47 % | 6.88 % | 6.47 % |
| Bruit blanc ajouté · 10 dB SNR | 11.41 % | 11.81 % | 11.41 % |

La campagne acoustique d’origine concerne la **1.1.0**. La colonne 1.2.0 réapplique les nouveaux réglages aux mêmes sorties brutes, **sans nouvelle inférence ni modification du modèle ou de la normalisation**. [Comparer les traitements](benchmarks/results/defaults-1.2.0-replay.md).

Le WER est un taux d’erreur pondéré par les mots de référence : plus il est bas, mieux c’est. Le nombre de tests automatisés ne mesure pas cette précision.

**Portée :** les locuteurs uniques, les microphones et les environnements d’origine ne sont pas documentés. Les bruits ajoutés sont des simulations. Cette campagne ne démontre pas encore la qualité sur plusieurs microphones physiques ni en bruit réel ; le protocole terrain reste à collecter.

[Résultats et intervalles d’incertitude](benchmarks/results/fleurs-fr-test-2026-11-13.md) · [Rapport JSON et CSV](benchmarks/results) · [Reproduire la mesure](benchmarks/README.md) · [Protocole terrain](benchmarks/PROTOCOL.md)

## Documentation et code

| Pour… | Ouvrir… |
| :-- | :-- |
| Installer, dicter et régler Voxcalibur | [Le guide d’utilisation](docs/UTILISATION.md) |
| Découvrir les changements de la 1.4.0 | [Les notes de version](docs/RELEASE-1.4.0.md) |
| Comprendre l’application indépendante | [L’architecture](docs/ARCHITECTURE.md) |
| Développer ou compiler | [Le guide de développement](docs/DEVELOPPEMENT.md) |
| Signaler un problème ou proposer une idée | [Les tickets GitHub](https://github.com/jossmair/Voxcalibur/issues) |

Voxcalibur est issu de Transcrinator et reprend les ajouts de sa version intégrée à Ergonatus. Il possède son propre moteur embarqué, ses dossiers, ses raccourcis et ses réglages.

### Licences

Le **code est sous licence [MIT](LICENSE)**. Parakeet Ultra : Moondream/NVIDIA, CC BY 4.0 ; conversion GGUF Q8 par mudler. Silero VAD : MIT. Les licences des modèles et runtimes, dont CUDA, sont incluses dans les distributions ; elles sont distinctes de celle du code.

---

<div align="center">

**Voxcalibur** · Dictée locale pour Windows<br>
[Installer](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/Voxcalibur-1.4.0-Installation.zip) · [Utiliser sans installation](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.0/Voxcalibur-1.4.0-Portable.zip) · [Voir le code](https://github.com/jossmair/Voxcalibur)

</div>
