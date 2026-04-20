@echo off
chcp 65001 > nul
cls

echo ═══════════════════════════════════════════════════════════
echo   TEST DES CORRECTIONS - DASHBOARD
echo ═══════════════════════════════════════════════════════════
echo.
echo CORRECTIONS APPLIQUÉES:
echo.
echo ✅ Suppression du time.sleep(2) qui bloque
echo ✅ Les données NE sont PLUS supprimées après rechargement
echo ✅ Calcul de secours des indicateurs si vides
echo ✅ Condition basée sur moyennes (pas seulement indicateurs)
echo ✅ Boutons Rafraîchir NE suppriment PLUS les données
echo.
echo ═══════════════════════════════════════════════════════════
echo   CE QUI DEVRAIT SE PASSER MAINTENANT:
echo ═══════════════════════════════════════════════════════════
echo.
echo 1. Admin sans données → Page d'accueil visible
echo 2. Admin importe CSV → Message succès
echo 3. Rechargement automatique IMMÉDIAT
echo 4. Dashboard admin s'affiche AVEC LES DONNÉES
echo 5. Les données NE DISPARAISSENT PLUS
echo.
echo ═══════════════════════════════════════════════════════════
pause

echo.
echo Lancement de Streamlit avec py...
streamlit run src/main.py

pause
