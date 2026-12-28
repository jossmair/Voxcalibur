<div align="center">

<img src="assets/voxcalibur.png" width="116" alt="Logo de Voxcalibur">

# Voxcalibur · Dictée vocale hors ligne pour Windows

Dictez dans un document, un mail ou un champ de texte. **Voxcalibur transcrit votre voix sur votre PC et insère le texte au curseur.** Aucun compte n’est nécessaire.

<img src="docs/media/platform.svg" width="800" alt="Windows 10 et 11 x64 · Hors ligne · Moteur inclus · Version 1.4.7">

<br>

<a href="https://github.com/jossmair/Voxcalibur/releases/download/v1.4.7/Voxcalibur-1.4.7-Installation.zip"><img src="docs/media/download-installer.svg" width="340" alt="Télécharger Voxcalibur 1.4.7 — Version installable"></a> <a href="https://github.com/jossmair/Voxcalibur/releases/download/v1.4.7/Voxcalibur-1.4.7-Portable.zip"><img src="docs/media/download-portable.svg" width="340" alt="Télécharger Voxcalibur 1.4.7 — Version portable"></a>

[Notes de la version 1.4.7](https://github.com/jossmair/Voxcalibur/releases/tag/v1.4.7) · [Guide d’utilisation](docs/UTILISATION.md)

</div>

## Dicter en trois gestes

1. Placez le curseur là où vous voulez écrire.
2. Appuyez puis relâchez **Maj gauche**. Parlez quand l’orbe indique que l’écoute a commencé.
3. Appuyez à nouveau sur **Maj gauche**. Le texte s’insère dans la fenêtre active et reste dans le presse-papiers.

## Voxcalibur à l’écran

<p align="center"><img src="docs/media/voxcalibur-1.4.0-pret.webp" width="900" alt="Voxcalibur est prêt à dicter"><br><em>Voxcalibur est prêt à dicter</em></p>

<p align="center"><img src="docs/media/voxcalibur-1.4.0-ecoute.webp" width="900" alt="Dictée en cours, avec l’orbe d’écoute"><br><em>Dictée en cours, avec l’orbe d’écoute</em></p>

<p align="center"><img src="docs/media/voxcalibur-1.4.0-menu-orbe.webp" width="900" alt="Menu de l’orbe : ouvrir Voxcalibur, masquer l’orbe ou quitter"><br><em>Menu de l’orbe : ouvrir Voxcalibur, masquer l’orbe ou quitter</em></p>

## Les réglages utiles

- **Orbe de dictée.** Il distingue la préparation, l’écoute et le traitement. Masquez-le d’un clic droit et réaffichez-le depuis la zone de notification. Le micro reste fermé en dehors de la dictée.
- **Microphone.** Le menu de la zone de notification permet d’actualiser le microphone par défaut sans redémarrer le logiciel.
- **Raccourci personnalisable.** Choisissez votre touche de déclenchement dans les réglages.
- **Dictionnaire personnel.** Ajoutez des noms propres, des villes, des produits ou des termes techniques, avec les variantes que vous souhaitez faire corriger. La capture montre uniquement l’exemple **Voxcalibur**.
- **Nombres et unités.** Conservez le texte du moteur ou choisissez l’écriture en chiffres ou en lettres. Le formatage des unités et la ponctuation des dictées courtes se règlent séparément.
- **Langues et accélération.** Interface en français, anglais, espagnol ou italien. La langue de l’interface se règle séparément de la dictée. Le moteur tourne sur CPU ou sur un GPU compatible CUDA ou Vulkan.

<p align="center">
  <img src="docs/media/orb-menu.png" width="360" alt="Menu de l’orbe avec l’option Masquer l’orbe">
  <img src="docs/media/shortcut.png" width="380" alt="Sélecteur du raccourci de dictée">
</p>

<p align="center">
  <img src="docs/media/dictionary.png" width="820" alt="Dictionnaire de démonstration avec un seul exemple : Voxcalibur">
</p>

## Installer ou utiliser sans installation

| Édition Windows x64 | Pour démarrer | Téléchargement |
| :-- | :-- | :-- |
| **Installable** | Décompressez l’archive, laissez les quatre fichiers ensemble et lancez `Installer-Voxcalibur.exe`. | [Télécharger le ZIP](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.7/Voxcalibur-1.4.7-Installation.zip) |
| **Portable** | Décompressez l’archive et lancez `Voxcalibur.exe` en laissant les dossiers fournis à côté. | [Télécharger le ZIP](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.7/Voxcalibur-1.4.7-Portable.zip) |

Les deux éditions incluent le moteur de reconnaissance et ses modèles : **aucun téléchargement supplémentaire pour dicter hors ligne**. Windows 10 ou 11 en 64 bits et un microphone autorisé sont nécessaires. 16 Go de RAM sont conseillés. Ni Python ni Ergonatus ne sont nécessaires pour utiliser ces éditions.

Depuis la version 1.4.7, la fenêtre À propos privilégie une mise à jour légère lorsque les modèles locaux correspondent au nouveau moteur. Sinon, elle propose le téléchargement complet. La mise à jour requiert une connexion ; la dictée reste hors ligne.

[Empreintes SHA-256](https://github.com/jossmair/Voxcalibur/releases/download/v1.4.7/SHA256SUMS.txt) · [Guide d’utilisation](docs/UTILISATION.md) · [Guide de développement](docs/DEVELOPPEMENT.md)

### Licences

Le code est sous [licence MIT](LICENSE). Parakeet Ultra : Moondream/NVIDIA, CC BY 4.0 ; conversion GGUF Q8 par mudler. Silero VAD : MIT. Les modèles et les composants d’exécution conservent leurs licences, incluses dans les distributions.
