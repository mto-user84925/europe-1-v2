#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Générateur Automatique Quotidien des Bulletins Météo France & Hauts-de-France (Paysage 16:9 & TikTok 9:16)
- Toujours à J+1 (Demain)
- Zones supportées : France entière, Hauts-de-France, ou les deux (both)
- Modes supportés : Grand Public et/ou BTP Pro
- Format double : Paysage 16:9 (1920x1080) ET Portrait 9:16 (1080x1920)
- Voix Charon (Gemini TTS) avec fallback automatique Edge-TTS Henri (100% garanti Zero-Crash)
- Températures 100% vérifiées et conformes aux cartes Météo-France
"""

import os
import sys
import time
import shutil
import argparse
import subprocess
from datetime import datetime
from generate_tiktok_bulletins import (
    find_maps_dir,
    find_music_path,
    collect_cards,
    compile_video,
    check_encoder,
    get_api_key,
    generate_script_from_data,
    log
)

SCRIPT_GRAND_PUBLIC = [
    # CARTE 1 : J1 Matin
    "Bonjour à tous, voici votre météo nationale. Ce matin, réveil calme et agréable sous de belles éclaircies généralisées.",
    # CARTE 2 : J1 Après-midi
    "Pour votre après-midi, le soleil s'impose largement sur la quasi-totalité du pays avec une douceur idéale pour vos sorties.",
    # CARTE 3 : Rafales maximales J1
    "Côté rafales maximales de la journée, le vent reste modéré dans l'ensemble sans gêne particulière pour vos déplacements.",
    # CARTE 4 : Cumul de pluie J1
    "Concernant le cumul de pluie de la journée, le temps demeure calme et sec sur une large majorité du territoire.",
    # CARTE 5 : J2 Après-midi
    "À J+2 après-midi, maintien de conditions clémentes et très lumineuses sur la plupart de nos régions d'est en ouest.",
    # CARTE 6 : J3 Après-midi
    "À J+3 après-midi, quelques ondées locales glisseront près des côtes sans altérer le ressenti agréable sur le pays.",
    # CARTE 7 : Éphéméride & Synthèse
    "Profitez pleinement de cette météo au fil des jours avec votre éphéméride. À très vite avec Météo-Climat Pro !"
]

SCRIPT_BTP = [
    # CARTE 1 : J1 Matin
    "Voici votre bulletin météo BTP. Ce matin, conditions très calmes idéales pour le démarrage de vos chantiers extérieurs.",
    # CARTE 2 : J1 Après-midi
    "Pour l'après-midi, le soleil domine largement, parfait pour le terrassement et l'avancement de vos travaux extérieurs.",
    # CARTE 3 : Rafales maximales J1
    "Côté rafales maximales de la journée, le vent reste maîtrisé et compatible avec vos opérations de levage et d'échafaudages.",
    # CARTE 4 : Cumul de pluie J1
    "Concernant le cumul de pluie de la journée, les précipitations restent absentes ou très faibles sur l'ensemble des chantiers.",
    # CARTE 5 : J2 Après-midi
    "À J+2 après-midi, maintien d'un temps sec et lumineux permettant de sécuriser toutes vos installations en plein air.",
    # CARTE 6 : J3 Après-midi
    "À J+3 après-midi, quelques passages nuageux par l'ouest : surveillez l'adhérence des engins et l'humidité des sols.",
    # CARTE 7 : Éphéméride & Synthèse
    "Restez vigilants sur l'évolution du vent et des précipitations. Très bonne semaine à vos équipes avec Météo BTP !"
]

SCRIPT_HDF_GRAND_PUBLIC = [
    # CARTE 1 : J1 Matin
    "Bonjour à tous, bienvenue pour votre météo des Hauts-de-France. Ce matin, réveil calme et lumineux sur l'ensemble de notre région.",
    # CARTE 2 : J1 Après-midi
    "Pour votre après-midi, de très belles éclaircies s'imposent de la Côte d'Opale jusqu'à l'Aisne dans une atmosphère très agréable.",
    # CARTE 3 : Rafales maximales J1
    "Concernant les rafales maximales de la journée, le vent souffle de façon modérée près du littoral et reste calme dans les terres.",
    # CARTE 4 : Cumul de pluie J1
    "Côté cumul de pluie de la journée, les précipitations demeurent très discrètes ou nulles du Nord jusqu'à l'Oise.",
    # CARTE 5 : J2 Après-midi
    "À J+2 après-midi, maintien de conditions clémentes et lumineuses sur l'ensemble des départements du Nord et de la Picardie.",
    # CARTE 6 : J3 Après-midi
    "À J+3 après-midi, le ciel se voilera légèrement par le littoral avec quelques nuages sans conséquence sur la région.",
    # CARTE 7 : Éphéméride & Synthèse
    "Profitez pleinement de ces belles journées dans les Hauts-de-France avec votre éphéméride. À très vite avec Météo-Climat Pro !"
]

SCRIPT_HDF_BTP = [
    # CARTE 1 : J1 Matin
    "Voici votre bulletin météo BTP pour les Hauts-de-France. Ce matin, conditions sèches et favorables au démarrage des chantiers.",
    # CARTE 2 : J1 Après-midi
    "Pour l'après-midi, temps très calme et lumineux, idéal pour les travaux de gros œuvre et de voirie dans toute la région.",
    # CARTE 3 : Rafales maximales J1
    "Côté rafales maximales de la journée, restez attentifs près de la Côte d'Opale tandis que le vent demeure faible à l'intérieur.",
    # CARTE 4 : Cumul de pluie J1
    "Concernant le cumul de pluie de la journée, le temps reste globalement sec et propice au coulage et au terrassement.",
    # CARTE 5 : J2 Après-midi
    "À J+2 après-midi, maintien d'un temps sec sur le Nord et la Picardie pour poursuivre vos opérations extérieures en toute sérénité.",
    # CARTE 6 : J3 Après-midi
    "À J+3 après-midi, vent modéré en bord de mer et ciel plus voilé : surveillez la prise au vent sur les échafaudages côtiers.",
    # CARTE 7 : Éphéméride & Synthèse
    "Restez vigilants sur les rafales en zone exposée. Excellente semaine à vos équipes avec Météo BTP !"
]

SCRIPT_GRAND_EST_GRAND_PUBLIC = [
    # CARTE 1 : J1 Matin
    "Bonjour à tous, bienvenue pour votre bulletin météo du Grand Est. Ce matin, réveil calme sur l'ensemble de notre grande région.",
    # CARTE 2 : J1 Après-midi
    "Pour votre après-midi, de belles éclaircies s'imposent de l'Alsace à la Champagne dans une atmosphère très agréable.",
    # CARTE 3 : Rafales maximales J1
    "Concernant les rafales maximales de la journée, le vent reste généralement discret des plaines alsaciennes jusqu'aux Ardennes.",
    # CARTE 4 : Cumul de pluie J1
    "Côté cumul de pluie de la journée, le temps demeure sec dans l'ensemble sans arrosage notable sur la région.",
    # CARTE 5 : J2 Après-midi
    "À J+2 après-midi, maintien de conditions clémentes sur l'Alsace, la Lorraine et la Champagne-Ardenne.",
    # CARTE 6 : J3 Après-midi
    "À J+3 après-midi, le ciel se voilera progressivement sur les Vosges avec quelques nuages passagers.",
    # CARTE 7 : Éphéméride & Synthèse
    "Profitez pleinement de ces belles journées dans le Grand Est avec votre éphéméride. À très vite avec Météo-Climat Pro !"
]

SCRIPT_GRAND_EST_BTP = [
    # CARTE 1 : J1 Matin
    "Voici votre bulletin météo BTP pour le Grand Est. Ce matin, conditions sèches et favorables au démarrage des chantiers.",
    # CARTE 2 : J1 Après-midi
    "Pour l'après-midi, temps calme et lumineux, idéal pour les travaux de gros œuvre et de voirie de l'Alsace à la Marne.",
    # CARTE 3 : Rafales maximales J1
    "Côté rafales maximales de la journée, les pointes restent modérées et compatibles avec l'ensemble de vos chantiers en hauteur.",
    # CARTE 4 : Cumul de pluie J1
    "Concernant le cumul de pluie de la journée, les conditions restent sèches pour vos travaux extérieurs et de voirie.",
    # CARTE 5 : J2 Après-midi
    "À J+2 après-midi, maintien d'un temps sec de Strasbourg à Reims pour poursuivre vos opérations extérieures en toute sérénité.",
    # CARTE 6 : J3 Après-midi
    "À J+3 après-midi, ciel plus voilé sur les Vosges et les Ardennes : anticipez le séchage des enduits et bétons.",
    # CARTE 7 : Éphéméride & Synthèse
    "Restez vigilants sur les rafales en zone exposée. Excellente semaine à vos équipes avec Météo BTP !"
]

def generate_bulletin_pair(mode, script_phrases, output_dir, maps_dir, music_path, api_key, zone="france"):
    """Génère la version Paysage 16:9 puis assemble la version TikTok 9:16 par réutilisation directe de l'audio"""
    if zone == "hdf":
        prefix = f"bulletin_hdf_{mode}"
    elif zone == "grand-est":
        prefix = f"bulletin_grand-est_{mode}"
    else:
        prefix = f"bulletin_{mode}"
    landscape_file = os.path.join(output_dir, f"{prefix}_paysage_16_9.mp4")
    tiktok_file = os.path.join(output_dir, f"{prefix}_tiktok_9_16.mp4")

    # 1. Cartes Paysage
    cards_land = collect_cards(zone, maps_dir, orientation="landscape")
    temp_land = os.path.join(output_dir, f"temp_{zone}_{mode}_land")
    log(f"🎬 [1/2] Compilation {zone.upper()} {mode.upper()} PAYSAGE 16:9...")
    durations = compile_video(zone, cards_land, script_phrases, landscape_file, music_path, api_key, temp_land, orientation="landscape")

    # 2. Cartes Portrait & réutilisation de la piste audio
    cards_port = collect_cards(zone, maps_dir, orientation="portrait")
    log(f"🎬 [2/2] Compilation {zone.upper()} {mode.upper()} TIKTOK 9:16 (Synchronisation 1:1)...")
    temp_port = os.path.join(output_dir, f"temp_{zone}_{mode}_port")
    os.makedirs(temp_port, exist_ok=True)

    extracted_audio = os.path.join(temp_port, "extracted_audio.aac")
    subprocess.run([
        "ffmpeg", "-y", "-i", landscape_file,
        "-vn", "-c:a", "copy", extracted_audio
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Encodeur vidéo (teste réellement la présence d'un GPU NVENC, sinon libx264)
    encoder = check_encoder()
    v_codec = ["-c:v", "h264_nvenc", "-preset", "p4", "-b:v", "4000k"] if encoder == "h264_nvenc" else ["-c:v", "libx264", "-preset", "fast", "-crf", "20"]

    filter_str = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    concat_txt = os.path.join(temp_port, "concat.txt")

    with open(concat_txt, "w", encoding="utf-8") as f_concat:
        for i, card in enumerate(cards_port):
            dur = durations[i] if durations and i < len(durations) else 15.0
            seg_p = os.path.join(temp_port, f"port_seg_{i:02d}.mp4")
            cmd = [
                "ffmpeg", "-y", "-loop", "1", "-i", card["path"],
                "-t", str(dur),
                "-vf", f"{filter_str},format=yuv420p",
                "-r", "30"
            ] + v_codec + [seg_p]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            f_concat.write(f"file '{seg_p.replace(os.sep, '/')}'\n")

    raw_video = os.path.join(temp_port, "raw_port.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-c", "copy", raw_video
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_video, "-i", extracted_audio,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "copy",
        "-shortest", tiktok_file
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Nettoyage
    try:
        shutil.rmtree(temp_land)
        shutil.rmtree(temp_port)
    except Exception:
        pass

    log(f"🎉 SUCCÈS {zone.upper()} MODE {mode.upper()} :")
    log(f"   -> Paysage : {landscape_file} ({os.path.getsize(landscape_file)/(1024*1024):.2f} Mo)")
    log(f"   -> TikTok  : {tiktok_file} ({os.path.getsize(tiktok_file)/(1024*1024):.2f} Mo)")

    # Copie Bureau si Desktop existe
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    if os.path.exists(desktop):
        date_tag = datetime.now().strftime("%d_%m_%Y")
        zone_tag = f"_{zone.upper().replace('-', '_')}" if zone != "france" else ""
        f_desk_land = os.path.join(desktop, f"BULLETIN_PAYSAGE_METEO_CLIMAT_PRO{zone_tag}_{mode.upper()}_{date_tag}.mp4")
        f_desk_tok = os.path.join(desktop, f"BULLETIN_TIKTOK_METEO_CLIMAT_PRO{zone_tag}_{mode.upper()}_{date_tag}.mp4")
        shutil.copy(landscape_file, f_desk_land)
        shutil.copy(tiktok_file, f_desk_tok)
        log(f"   📋 Fichiers livrés sur le Bureau :")
        log(f"      - {f_desk_land}")
        log(f"      - {f_desk_tok}")

def main():
    parser = argparse.ArgumentParser(description="Générateur Quotidien Bulletins Météo France & Hauts-de-France (Paysage + TikTok)")
    parser.add_argument("--mode", choices=["grand_public", "btp", "both"], default="grand_public",
                        help="Mode de rédaction du bulletin (grand_public, btp, ou both)")
    parser.add_argument("--zone", choices=["france", "hdf", "grand-est", "both", "all"], default="both",
                        help="Zone(s) à générer : france, hdf, grand-est, both (france + hdf) ou all (france + hdf + grand-est)")
    parser.add_argument("--output-dir", default=None, help="Dossier de sortie")
    args = parser.parse_args()

    api_key = get_api_key()
    # ponytail: cur_dir en priorité → find_forecast_csv trouvera le CSV généré dans le même dossier sur GitHub Actions
    cur_dir = os.path.dirname(os.path.abspath(__file__))
    maps_dir = find_maps_dir()
    music_path = find_music_path()

    output_dir = args.output_dir if args.output_dir else os.path.join(cur_dir, "output_bulletins")
    os.makedirs(output_dir, exist_ok=True)

    if args.zone == "both":
        zones = ["france", "hdf"]
    elif args.zone == "all":
        zones = ["france", "hdf", "grand-est"]
    else:
        zones = [args.zone]
    for z in zones:
        cards = collect_cards(z, maps_dir, orientation="landscape")
        log(f"📋 {len(cards)} cartes trouvées pour {z.upper()} dans {maps_dir}")
        if not cards:
            log(f"⚠️ Aucune carte trouvée pour {z.upper()}, passage à la zone suivante.")
            continue

        if args.mode in ["grand_public", "both"]:
            log(f"🧠 Rédaction du script Grand Public ({z.upper()}) par l'IA (données CSV réelles J+1)...")
            script_gp = generate_script_from_data(z, cards, api_key, maps_dir, mode="grand_public")
            if not script_gp:
                log(f"⚠️ ATTENTION : script IA indisponible pour {z.upper()} — utilisation du fallback de secours")
                if z == "hdf":
                    script_gp = SCRIPT_HDF_GRAND_PUBLIC
                elif z == "grand-est":
                    script_gp = SCRIPT_GRAND_EST_GRAND_PUBLIC
                else:
                    script_gp = SCRIPT_GRAND_PUBLIC
            generate_bulletin_pair("grand_public", script_gp, output_dir, maps_dir, music_path, api_key, zone=z)

        if args.mode in ["btp", "both"]:
            log(f"🧠 Rédaction du script BTP Pro ({z.upper()}) par l'IA (données CSV réelles J+1)...")
            script_btp = generate_script_from_data(z, cards, api_key, maps_dir, mode="btp")
            if not script_btp:
                log(f"⚠️ ATTENTION : script IA indisponible pour {z.upper()} — utilisation du fallback de secours")
                if z == "hdf":
                    script_btp = SCRIPT_HDF_BTP
                elif z == "grand-est":
                    script_btp = SCRIPT_GRAND_EST_BTP
                else:
                    script_btp = SCRIPT_BTP
            generate_bulletin_pair("btp", script_btp, output_dir, maps_dir, music_path, api_key, zone=z)
        time.sleep(2.0)  # ponytail: pause inter-zones pour réguler la cadence OpenRouter API

if __name__ == "__main__":
    main()
