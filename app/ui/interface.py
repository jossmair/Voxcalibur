"""Localized display strings. Stored settings and dictionary IDs never change language."""

from PySide6.QtCore import Qt, QRect, QSize
from PySide6.QtGui import QPainter, QColor, QPixmap, QIcon, QPen, QPainterPath, QFont, QFontMetrics
from PySide6.QtWidgets import (
    QWidget,
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QButtonGroup,
    QCheckBox,
    QLabel,
)
from app.ui.premium import asset, Chrome
from app.ui.caption_button import CaptionButton

LANGS = {"fr": "Français", "en": "English", "es": "Español", "it": "Italiano"}
ROWS = """Rechercher un mot ou une erreur…|Search words or errors…|Buscar palabra o error…|Cerca parola o errore…
Mot correct|Word|Palabra|Parola
Erreurs|Errors|Errores|Errori
mot|word|palabra|parola
mots|words|palabras|parole
Filtrer les variantes…|Filter variants…|Filtrar variantes…|Filtra varianti…
Cliquez pour exclure ou rétablir.|Click to exclude or restore.|Pulsa para excluir o restaurar.|Clicca per escludere o ripristinare.
Activez cette option pour proposer des variantes à partir du mot et de ses erreurs.|Enable to suggest variants of this word and its errors.|Activa para sugerir variantes de la palabra y sus errores.|Attiva per suggerire varianti della parola e dei suoi errori.
Aucun résultat|No matches|Sin resultados|Nessun risultato
Nouveau mot|New word|Nueva palabra|Nuova parola
Saisissez votre premier mot à droite.|Enter your first word on the right.|Escribe la primera palabra a la derecha.|Inserisci la prima parola a destra.
Ex. Boccareno|E.g. Boccareno|Ej. Boccareno|Es. Boccareno
Saisissez un mot dans la liste.|Enter a word in the list.|Escribe una palabra en la lista.|Inserisci una parola nella lista.
Saisissez le mot correct|Enter the correct word|Escribe la palabra correcta|Inserisci la parola corretta
Aucune erreur saisie|No errors entered|Sin errores|Nessun errore
Une erreur par ligne|One error per line|Un error por línea|Un errore per riga
Chiffres et lettres|Numbers and words|Cifras y letras|Cifre e lettere
Nombres en français dans une expression, par exemple six juin et 6 juin. Attention aux dates.|French numbers in phrases, e.g. six juin and 6 juin. Check dates.|Números en francés en frases, como six juin y 6 juin. Revisa las fechas.|Numeri francesi nelle frasi, come six juin e 6 juin. Verifica le date.
Tester le dictionnaire|Test dictionary|Probar diccionario|Prova dizionario
Texte reconnu par Parakeet|Text recognized by Parakeet|Texto reconocido por Parakeet|Testo riconosciuto da Parakeet
Texte après correction|Corrected text|Texto corregido|Testo corretto
Formes actives|Active forms|Formas activas|Forme attive
Cliquez pour exclure ou rétablir une forme.|Click to exclude or restore a form.|Pulsa para excluir o restaurar una forma.|Clicca per escludere o ripristinare una forma.
Aucune variante pour ces réglages.|No variants for these settings.|Sin variantes con estos ajustes.|Nessuna variante con queste opzioni.
Choisissez au moins une option.|Choose at least one option.|Elige al menos una opción.|Scegli almeno un’opzione.
Une même forme désigne plusieurs mots|This form matches several words|Esta forma corresponde a varias palabras|Questa forma corrisponde a più parole
Dictionnaire enregistré|Dictionary saved|Diccionario guardado|Dizionario salvato
Les corrections sont actives.|Corrections are active.|Correcciones activas.|Correzioni attive.
Annuler la suppression|Undo deletion|Deshacer eliminación|Annulla eliminazione
Écarter les modifications|Discard changes|Descartar cambios|Ignora modifiche
Modifications en attente|Unsaved changes|Cambios pendientes|Modifiche in sospeso
Continuer à modifier|Keep editing|Seguir editando|Continua a modificare
Modifier le mot|Edit word|Editar palabra|Modifica parola
Formes ambiguës ignorées|Ambiguous forms skipped|Formas ambiguas omitidas|Forme ambigue ignorate
Aperçu des variantes générées|Generated variants|Variantes generadas|Varianti generate
Double-cliquez sur une erreur pour ajouter des variantes ou tester une phrase.|Double-click an error to add variants or test a sentence.|Haz doble clic en un error para añadir variantes o probar una frase.|Fai doppio clic su un errore per aggiungere varianti o provare una frase.
Variantes|Variants|Variantes|Varianti
Erreurs possibles · une par ligne|Possible errors · one per line|Errores posibles · uno por línea|Errori possibili · uno per riga
Variantes automatiques|Automatic variants|Variantes automáticas|Varianti automatiche
Mots séparés ou collés|Word spacing|Separación|Spaziatura
Consonnes doubles|Double consonants|Consonantes dobles|Consonanti doppie
Sons proches|Similar sounds|Sonidos similares|Suoni simili
Tester une phrase avant enregistrement|Try a sentence before saving|Probar antes de guardar|Prova prima di salvare
Appliquer|Apply|Aplicar|Applica
Annuler|Cancel|Cancelar|Annulla
Rechercher une mise à jour|Check for updates|Buscar actualizaciones|Cerca aggiornamenti
Installer la mise à jour|Install update|Instalar actualización|Installa aggiornamento
Voxcalibur est à jour.|Voxcalibur is up to date.|Voxcalibur está actualizado.|Voxcalibur è aggiornato.
Recherche en cours…|Checking…|Buscando…|Ricerca…
Mise à jour en cours…|Updating…|Actualizando…|Aggiornamento…
Vérification…|Verifying…|Verificando…|Verifica…
Échec de la mise à jour. Réessayez.|Update failed. Try again.|Actualización fallida. Inténtalo de nuevo.|Aggiornamento fallito. Riprova.
Terminez la dictée en cours.|Finish dictation first.|Termina el dictado.|Termina la dettatura.
Mise à jour légère|Light update|Actualización ligera|Aggiornamento leggero
Version complète|Full version|Versión completa|Versione completa
Connexion à GitHub impossible.|Cannot reach GitHub.|No se puede conectar a GitHub.|Connessione a GitHub non riuscita.
Archive non vérifiée. Installation annulée.|Verification failed. Install cancelled.|Verificación fallida. Instalación cancelada.|Verifica fallita. Installazione annullata.
Moteur différent. Version complète requise.|Engine mismatch. Full version needed.|Motor distinto. Se requiere la versión completa.|Motore diverso. Serve la versione completa.
Espace disque insuffisant.|Insufficient disk space.|Espacio insuficiente.|Spazio insufficiente.
Mise à jour installée.|Update installed.|Actualización instalada.|Aggiornamento installato.
Masquer l’orbe|Hide orb|Ocultar orbe|Nascondi sfera
Afficher l’orbe|Show orb|Mostrar orbe|Mostra sfera
Actualisation après la dictée…|Refreshing after dictation…|Se actualizará al terminar el dictado…|Aggiornamento dopo la dettatura…
Actualisation du microphone…|Refreshing microphone…|Actualizando el micrófono…|Aggiornamento microfono…
Actualiser le microphone|Refresh microphone|Actualizar micrófono|Aggiorna microfono
Microphone par défaut|Default microphone|Micrófono predeterminado|Microfono predefinito
Vérifiez le microphone par défaut dans Windows.|Check the default microphone in Windows.|Comprueba el micrófono predeterminado de Windows.|Controlla il microfono predefinito di Windows.
Dictée locale|Local dictation|Dictado local|Dettatura locale
Dictionnaire|Dictionary|Diccionario|Dizionario
Préférences|Preferences|Preferencias|Preferenze
À propos|About|Acerca de|Informazioni
Touche de déclenchement|Activation key|Tecla de activación|Tasto di attivazione
Écriture des nombres|Number format|Formato de números|Formato dei numeri
Unités abrégées|Short units|Abreviar unidades|Abbrevia unità
Démarrage Windows|Start with Windows|Inicio con Windows|Avvio con Windows
À l’ouverture de session|When signing in|Al iniciar sesión|All’accesso
Langue de dictée|Dictation language|Idioma del dictado|Lingua di dettatura
Booster avec la carte graphique|GPU acceleration|Aceleración gráfica|Accelerazione GPU
Dictées courtes sans ponctuation|No punctuation for short dictations|Dictados breves sin puntuación|Dettature brevi senza punteggiatura
Moins de 5 mots|Fewer than 5 words|Menos de 5 palabras|Meno di 5 parole
Tel que dicté|As dictated|Tal como se dicta|Come dettato
En chiffres|Digits|En cifras|In cifre
En lettres|Words|En letras|In lettere
Auto détection|Auto detect|Detección automática|Automatico
Prêt|Ready|Listo|Pronto
Chargement…|Loading…|Cargando…|Caricamento…
Initialisation du moteur.|Starting the engine.|Iniciando el motor.|Avvio del motore.
Écoute…|Listening…|Escuchando…|In ascolto…
Transcription…|Transcribing…|Transcribiendo…|Trascrizione…
Erreur|Error|Error|Errore
Fermé|Closed|Cerrado|Chiuso
Microphone fermé.|Microphone off.|Micrófono apagado.|Microfono spento.
{} pour parler.|Press {} to speak.|Pulsa {} para hablar.|Premi {} per parlare.
{} pour arrêter.|Press {} to stop.|Pulsa {} para parar.|Premi {} per fermare.
Réessayez avec {}.|Try again with {}.|Reintenta con {}.|Riprova con {}.
Maj gauche|Left Shift|Mayús izquierda|Maiusc sinistro
Maj droite|Right Shift|Mayús derecha|Maiusc destro
Tous|All|Todos|Tutti
Noms propres|Proper names|Nombres propios|Nomi propri
Villes|Cities|Ciudades|Città
Produits|Products|Productos|Prodotti
Mots techniques|Technical terms|Tecnicismos|Termini tecnici
À classer|Unsorted|Sin clasificar|Da classificare
Mot ou nom correct|Correct word or name|Palabra o nombre correcto|Parola o nome corretto
Erreurs habituelles|Common mistakes|Errores habituales|Errori frequenti
Catégorie|Category|Categoría|Categoria
Ajouter un mot|Add word|Añadir palabra|Aggiungi parola
Supprimer|Delete|Eliminar|Elimina
Enregistrer|Save|Guardar|Salva
Langue de l’interface|Interface language|Idioma de la interfaz|Lingua dell’interfaccia
Afficher la lumière du micro|Show microphone glow|Iluminar el micrófono|Illumina il microfono
Garder la fenêtre au premier plan|Always on top|Siempre visible|Sempre in primo piano
Séparez les variantes par des virgules.|Separate variants with commas.|Separa las variantes con comas.|Separa le varianti con virgole.
Fermer le dictionnaire|Close dictionary|Cerrar diccionario|Chiudi dizionario
Cliquez pour choisir une catégorie.|Click to select a category.|Elige una categoría.|Scegli una categoria.
Indiquez le mot ou nom correct pour cette ligne.|Enter the correct word or name.|Escribe la palabra correcta.|Inserisci la parola corretta.
Une même erreur correspond à plusieurs mots. Modifiez les lignes concernées.|One variant matches several words. Edit the conflicting rows.|Una variante coincide con varias palabras. Corrige las filas.|Una variante corrisponde a più parole. Correggi le righe.
Enregistrement impossible. Vos modifications restent ici ; réessayez.|Could not save. Please retry.|No se pudo guardar. Inténtalo de nuevo.|Salvataggio non riuscito. Riprova.
Réduire|Minimize|Minimizar|Riduci
Agrandir ou restaurer|Maximize or restore|Ampliar o restaurar|Ingrandisci o ripristina
Masquer|Hide|Ocultar|Nascondi
Démarrer ou arrêter la dictée|Start or stop dictation|Iniciar o detener el dictado|Avvia o ferma la dettatura
Fermer|Close|Cerrar|Chiudi
Dictée locale hors ligne.|Offline dictation.|Dictado sin conexión.|Dettatura offline."""
TEXT = {
    lang: {r[0]: r[i] for r in (line.split("|") for line in ROWS.splitlines())}
    for i, lang in enumerate(LANGS)
}


def translator(lang):
    return lambda key: TEXT.get(lang, TEXT["fr"]).get(key, key)


class Library(Chrome):
    def __init__(self, dictionary=False):
        super().__init__()
        self.dictionary = dictionary
        self.art = QPixmap(str(asset("library.png")))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(self.rect().adjusted(1, 1, -1, -1), 18, 18)
        p.setClipPath(path)
        p.drawPixmap(self.rect(), self.art)
        p.fillRect(self.rect(), QColor(12, 6, 2, 70))
        if self.dictionary:
            p.fillRect(self.rect().adjusted(12, 12, -12, -12), QColor(15, 10, 7, 86))
        p.setPen(QPen(QColor("#c38b44"), 2))
        p.drawPath(path)


def flag(code):
    pix = QPixmap(96, 66)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(2, 2, 92, 62, 12, 12)
    p.setClipPath(path)
    if code == "en":
        p.fillRect(pix.rect(), QColor("#163670"))
        for color, size in [("white", 13), ("#d12740", 5)]:
            p.setPen(QPen(QColor(color), size))
            p.drawLine(0, 0, 96, 66)
            p.drawLine(0, 66, 96, 0)
        for color, size in [("white", 22), ("#d12740", 13)]:
            p.setPen(QPen(QColor(color), size))
            p.drawLine(48, 0, 48, 66)
            p.drawLine(0, 33, 96, 33)
    elif code == "es":
        p.fillRect(pix.rect(), QColor("#ba1831"))
        p.fillRect(0, 17, 96, 32, QColor("#ffc436"))
    else:
        for i, c in enumerate(["#174ba1" if code == "fr" else "#13885a", "white", "#da3342"]):
            p.fillRect(32 * i, 0, 32, 66, QColor(c))
    p.setPen(QPen(QColor("#efbb70"), 4))
    p.drawPath(path)
    p.end()
    return QIcon(pix)


class Options(QDialog):
    def __init__(self, w):
        super().__init__(w, Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(540, 370)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        shell = Library()
        outer.addWidget(shell)
        layout = QVBoxLayout(shell)
        layout.setContentsMargins(26, 20, 26, 24)
        bar = Chrome()
        row = QHBoxLayout(bar)
        row.setContentsMargins(0, 0, 0, 0)
        title = QLabel()
        title.setStyleSheet("font:bold 23px Georgia;color:#ffe1aa")
        row.addWidget(title, 1)
        close = CaptionButton(True)
        close.clicked.connect(self.reject)
        row.addWidget(close)
        layout.addWidget(bar)
        subtitle = QLabel()
        layout.addWidget(subtitle)
        grid = QGridLayout()
        layout.addLayout(grid)
        self.group = QButtonGroup(self)
        self.glow = QCheckBox()
        self.pin = QCheckBox()
        for box in (self.glow, self.pin):
            box.setStyleSheet(
                "font:14px 'Segoe UI';color:white;background:rgba(20,10,4,185);padding:6px;border-radius:6px"
            )
            layout.addWidget(box)
        self.glow.setChecked(w.preferences.mic_glow)
        self.pin.setChecked(w.preferences.always_on_top)
        save = QPushButton()
        save.clicked.connect(self.accept)
        layout.addWidget(save, 0, Qt.AlignRight)

        def select(code):
            self.code = code
            t = translator(code)
            title.setText(t("Préférences"))
            subtitle.setText(t("Langue de l’interface"))
            close.setAccessibleName(t("Fermer"))
            self.glow.setText(t("Afficher la lumière du micro"))
            self.pin.setText(t("Garder la fenêtre au premier plan"))
            save.setText(t("Enregistrer"))

        for i, (code, name) in enumerate(LANGS.items()):
            b = QPushButton(flag(code), "  " + name)
            b.setIconSize(QSize(36, 25))
            b.setCheckable(True)
            b.setAutoDefault(False)
            b.setStyleSheet(
                "QPushButton{background:#21150e;text-align:left} QPushButton:checked{background:#653510;border:2px solid #ffc361} QPushButton:hover{border:1px solid #ffe6aa}"
            )
            self.group.addButton(b)
            grid.addWidget(b, i // 2, i % 2)
            b.clicked.connect(lambda _, key=code: select(key))
            b.setChecked(code == w.preferences.ui_language)
        select(w.preferences.ui_language)


class Corner(QWidget):
    """Resize around the opposite corner, preserving the original art ratio."""

    def __init__(self, parent, x, y):
        super().__init__(parent)
        self.xsign = x
        self.ysign = y
        self.setCursor(Qt.SizeFDiagCursor if x == y else Qt.SizeBDiagCursor)
        self.setFixedSize(21, 21)
        self.origin = None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.origin = event.globalPosition().toPoint()
            self.before = self.window().geometry()
            self.window()._normal_rect = None

    def mouseReleaseEvent(self, event):
        self.origin = None

    def mouseMoveEvent(self, event):
        if self.origin is None:
            return
        w = self.window()
        a = w.screen().availableGeometry()
        r = self.before
        delta = event.globalPosition().toPoint() - self.origin
        dx, dy = delta.x() * self.xsign, delta.y() * self.ysign
        change = dx if abs(dx) > abs(dy) else dy * 4 / 3
        mw = a.right() - r.left() + 1 if self.xsign > 0 else r.right() - a.left() + 1
        mh = a.bottom() - r.top() + 1 if self.ysign > 0 else r.bottom() - a.top() + 1
        width = max(w.minimumWidth(), min(round(r.width() + change), mw, mh * 4 // 3))
        height = round(width * 0.75)
        w.setGeometry(
            r.left() if self.xsign > 0 else r.right() + 1 - width,
            r.top() if self.ysign > 0 else r.bottom() + 1 - height,
            width,
            height,
        )


def localized_surface(art, t=None):
    """Restore the vertical lighting beneath baked-in labels once per language."""
    surface = art.copy()
    p = QPainter(surface)
    p.setRenderHint(QPainter.SmoothPixmapTransform)

    def restore(x, y, width, height):
        area = QRect(x, y, width, height)
        p.drawPixmap(area, art, QRect(x, y - 2, width, 2))
        # Blend matching columns so the illuminated edges continue across the text.
        for offset in range(height):
            p.setOpacity((offset + 0.5) / height)
            p.drawPixmap(QRect(x, y + offset, width, 1), art, QRect(x, y + height, width, 1))
        p.setOpacity(1)

    restore(513, 305, 280, 80)
    for x, y in ((750, 683), (1295, 683), (1300, 790), (1294, 903)):
        restore(x - 5, y - 4, 82, 50)
    from PySide6.QtGui import QRadialGradient

    def shade_text(x,y,radius):
        shade = QRadialGradient(x,y,radius)
        shade.setColorAt(0,QColor(6,3,1,72))
        shade.setColorAt(1,Qt.transparent)
        p.fillRect(x-radius,y-radius,radius*2,radius*2,shade)

    shade_text(710,350,230)
    french = t is None
    if french:
        t = translator("fr")

    def line(key, x, y, width, height, size, serif=False):
        rect = QRect(x, y, width, height)
        restore(x, y, width, height)
        if size == 19:
            shade_text(x+100,y+15,145)
        font = QFont("Georgia" if serif else "Segoe UI")
        text = t(key)
        if size == 16:
            text = text.upper()
        font.setPixelSize(size)
        while QFontMetrics(font).horizontalAdvance(text) > width - 3 and size > 12:
            size -= 1
            font.setPixelSize(size)
        p.setFont(font)
        p.setPen(QColor("#ffe3b2" if size <= 16 else "#fffaf0"))
        p.drawText(rect, Qt.AlignLeft | Qt.AlignVCenter, text)

    if not french:
        line("Dictée locale", 310, 178, 338, 64, 48, True)
        for key, y in zip(("Dictée locale", "Dictionnaire", "Préférences", "À propos"), (260, 327, 390, 485)):
            line(key, 91, y, 147, 36, 20)
        line("Préférences", 384, 457, 217, 50, 34, True)
        line("Dictionnaire", 1193, 468, 151, 35, 22, True)
        for key, x, y, width in [
            ("Touche de déclenchement", 416, 541, 390),
            ("Écriture des nombres", 966, 541, 380),
            ("Unités abrégées", 416, 668, 316),
            ("Démarrage Windows", 966, 668, 315),
            ("Langue de dictée", 416, 768, 390),
            ("Booster avec la carte graphique", 960, 784, 330),
            ("Dictées courtes sans ponctuation", 416, 893, 520),
        ]:
            line(key, x, y, width, 30, 16)
    line("À l’ouverture de session", 967, 698, 305, 33, 19)
    line("Moins de 5 mots", 416, 923, 280, 29, 19)
    line("250 grammes → 250 g" if french else "250 g", 416, 698, 300, 33, 19)
    p.end()
    return surface
