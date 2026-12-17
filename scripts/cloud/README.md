# Maszyna w chmurze (GCP) i viewer za logowaniem

Projekt: `viewer/ARCHITECTURE.md` §13a. Kolejność jednorazowej konfiguracji:

## 1. Maszyna `adk` (Compute Engine, Ubuntu 24.04)
Repo na gałęzi `cloud-runs`, `.venv` (uv, Python 3.13), `.env` z cabbage — jak w instrukcji startowej. Potem:
```bash
cd ~/Artificial-Degree-Printer && git pull origin main
bash scripts/cloud/setup_vm.sh        # LFS, bun, build viewera, usługi adk-viewer i adk-save, cron bezczynności
```
Po każdej zmianie viewera w `main`: `git pull origin main && bash scripts/cloud/setup_vm.sh`.

## 2. Firebase (projekt viewera)
- Authentication → Sign-in method → **Email/Password**: włącz.
- Authentication → Settings → **User actions**: odznacz **Enable create (sign-up)**.
- Authentication → Users → **Add user** (konta zakłada tylko właściciel).
- Authentication → **Templates** → **Password reset** → ołówek → **Customize action URL**: `https://<id projektu>.web.app/auth/action` (link z maila otwiera stronę viewera z nowym hasłem).
- Project settings → Your apps → aplikacja Web (dodaj, jeśli nie ma) → `apiKey`, `authDomain`, `projectId` do `viewer/.env`.

## 3. Bramka (Cloud Run) — w Cloud Shell projektu maszyny
```bash
gcloud config set project <ID projektu maszyny>
gcloud compute scp --recurse --zone europe-central2-a adk:~/Artificial-Degree-Printer/scripts/cloud/gateway ~/gateway
bash ~/gateway/deploy.sh <ID projektu Firebase>
```
Na końcu wypisze `NUXT_PUBLIC_GATEWAY=https://…` → do `viewer/.env`.

## 4. Wdrożenie viewera — GitHub Actions, samo
1. Google Cloud console **projektu Firebase** → IAM → Service accounts → Create: `github-deploy`, rola **Firebase Hosting Admin** → Keys → Add key → JSON.
2. GitHub → repo → Settings → Secrets and variables → Actions:
   - **Secrets**: `FIREBASE_SERVICE_ACCOUNT` = cała zawartość pliku JSON (potem plik usuń z dysku).
   - **Variables** (wszystkie opcjonalne): `FIREBASE_CONFIG` = cały `firebaseConfig` aplikacji Web skopiowany z konsoli (włącza logowanie; klucz prywatny w nim zatrzymuje deploy), `GATEWAY_URL` (z kroku 3); projekt bierze się z klucza konta usługi.
3. Każdy push na `main` albo `cloud-runs` (także ten z maszyny przy wyłączaniu) wdraża viewer z historią obu gałęzi. Ręcznie: Actions → Deploy viewer → Run workflow.

Lokalny `bun run deploy` dalej działa (wtedy `viewer/.env` jak w `viewer/.env.example`).

## 5. Zapis wyników — dostęp do GitHuba z maszyny (jednorazowo)
Bez tego push z maszyny się nie uda (do 16.12 nie udał się ani jeden). Na maszynie:
```bash
cd ~/Artificial-Degree-Printer
git config credential.helper store
git push origin HEAD:cloud-runs   # login: nazwa konta GitHub, hasło: fine-grained token (tylko to repo, Contents: Read and write)
```
Token zapisze się w `~/.git-credentials`, więc kolejne pushe (przycisk, wyłączenie) pójdą same. Sprawdzenie: przycisk **Zapisz wyniki** pokazuje wyjście gita; historia prób w `~/adk_save.log`.

## Na co dzień
- web.app → logowanie → **Na żywo** → **Włącz** maszynę → Uruchom / konsola / podgląd jak lokalnie.
- Wyniki: przycisk **Zapisz wyniki** (karta maszyny na Na żywo, „Wyniki na dysku” w Historii) i przy każdym wyłączeniu maszyny (przycisk, bezczynność 30 min, limit 6 h) idą na `cloud-runs`, a po kilku minutach są w Historii na web.app (GitHub Actions). Lokalnie: `git fetch && git merge origin/cloud-runs`.
- Bez viewera: SSH, `tmux`, `bash scripts/cloud/run_and_stop.sh <zadanie>`.
