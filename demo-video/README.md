# Enregistrement de démonstration E-Bank

La capture et le MP4 restent sur le poste et sont exclus de Git. La capture du bureau Windows peut inclure Chrome et Telegram réel. Elle ne capture pas le microphone. FFmpeg portable provient de `target/qa-python` via `imageio-ffmpeg`.

## Procédure

1. Démarrer le projet et le bot avec `.start.ps1` puis `.start.ps1 bot`.
2. Attendre `.scriptshealth-check.ps1`.
3. Fermer les fenêtres qui pourraient exposer des identifiants, des logs ou des conversations sans lien avec le bot.
4. Vérifier la session Chrome et Telegram. Le compte client doit pouvoir utiliser le bot réel.
5. Démarrer `.demo-videostart-capture.ps1`.
6. Parcourir les séquences authentiques selon `narration_fr.txt`. Il faut inclure l’association par `/start CODE`, le vrai message, le récapitulatif, le bouton de confirmation, la référence Angular et `/status`.
7. Terminer par `.demo-videostop-capture.ps1`, puis `.demo-videoinalize.ps1`.

L’enregistrement capture tout l’écran. Garder uniquement les fenêtres de démonstration à l’écran. Le SRT propose une chronologie cible. Si le parcours réel dure différemment, ajuster le SRT avant l’assemblage.

La narration écrite est fournie. Aucun audio ni musique n’est ajouté à la vidéo tant que la piste audio n’a pas été générée et vérifiée.
