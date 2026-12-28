# ✦ StarLand

Bot Discord communautaire violet/lavande, développé avec Python, discord.py et PostgreSQL.

## Inclus
- Commandes slash et préfixe `*` pour les commandes hybrides.
- Permissions Owner/Admin/Mod vérifiées côté serveur.
- PostgreSQL : réglages, vocaux temporaires, niveaux, économie, modération, tickets et suggestions.
- Vocaux temporaires : création au join, propriétaire persistant, masquage, limite, verrouillage, autorisations, expulsion, suppression quand vide.
- Modération : avertissements/dossiers, effacement des avertissements, timeout, kick, ban, unban, purge, slowmode, lock/unlock.
- Niveaux avec XP anti-spam et annonces configurables.
- Économie virtuelle Étoiles ✦ : daily, weekly, work, transferts, solde.
- Tickets privés, prise en charge et fermeture.
- Suggestions publiées et décisions staff.
- Bienvenue à l’arrivée uniquement, rôle automatique, sondages et annonces.
- Filtre anti-liens et anti-invitations activable.
- Création d’emotes et stickers depuis une image jointe (permissions et quotas Discord requis).
- Notifications Twitch par interrogation périodique de l'API Helix.
- Configuration des salons par commandes.
- Aucun message de départ.

## Installation locale (Windows)
1. Installe Python 3.12+ et PostgreSQL 16+.
2. Crée une base `starland` et un utilisateur PostgreSQL.
3. Copie `.env.example` vers `.env`, puis remplis les valeurs.
4. Sur Windows, lance `install.bat` une première fois, puis `start.bat` après configuration. Sinon, dans un terminal à la racine :
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python main.py
   ```
5. Dans le portail Discord Developer, active **Server Members Intent** et **Message Content Intent**. Invite le bot avec `bot` + `applications.commands` et les permissions adaptées (Manage Channels, Manage Roles si nécessaire, Moderate Members, Kick/Ban Members, Manage Messages, Move Members, View Channels, Send Messages, Embed Links, Read Message History).
6. Vérifie que le bot possède les permissions Discord réellement nécessaires et que son rôle est au-dessus des rôles qu'il doit modérer.

## Lancement Docker
1. Copie `.env.example` vers `.env` et complète-le.
2. Définis `POSTGRES_PASSWORD` dans ton environnement ou modifie sa valeur dans `docker-compose.yml`.
3. Lance `docker compose up -d --build`.

## Configuration dans Discord
- `/setup` : état des destinations configurées.
- `/setchannel welcome #salon`, `modlog`, `levels`, `suggestions`, `tickets`, `voice_category`, `twitch`, `announcements`.
- `/setvoicecreate #vocal-déclencheur`
- `/setvoicecategory catégorie`
- `/voicetemplate ✦ {name}`

Le bot n'envoie volontairement **aucun message lorsqu'un membre quitte**.

## Variables nécessaires
- `DISCORD_TOKEN`, `DATABASE_URL`, `OWNER_ID`, `ADMIN_ROLE_ID`, `MOD_ROLE_ID`, `GUILD_ID`.
- `TWITCH_CLIENT_ID` et `TWITCH_CLIENT_SECRET` pour les alertes automatiques Twitch.
- `TWITCH_CHANNEL` est le login Twitch à surveiller.

## Important : état réel du projet
Cette version est une base fonctionnelle étendue, pas une certification de production. Elle doit être testée sur un serveur de développement avec les permissions et versions de Discord réellement utilisées. Les systèmes qui demandent des identifiants externes ne fonctionneront pas avant configuration. La boutique/inventaire reste un emplacement simple à personnaliser ; les récompenses de rôles, automod avancé (anti-raid/anti-spam), génération d'emotes/stickers par IA, transcripts de tickets et panneau graphique interactif complet ne sont pas inclus dans cette version. Les commandes de jeu d'argent ou de pari ne sont pas incluses. Aucun secret ne doit être ajouté au dépôt ou partagé.

## Sécurité
Ne partage jamais le token du bot. Si tu l'as déjà publié, régénère-le dans le portail développeur Discord. Sauvegarde régulièrement PostgreSQL (`pg_dump`).
