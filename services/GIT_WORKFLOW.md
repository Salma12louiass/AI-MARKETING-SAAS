# 🔄 Git Workflow - AI Marketing SaaS Services

Workflow Git pour le développement collaboratif des services IA.

---

## 🌳 Structure des Branches

```
main (protégée)
  ↑
  merge (après approbation Lead Dev)
  ↑
develop (branche de développement principal)
  ↑
  merge (après review & approbation)
  ↑
feature/xxx (branches des développeurs)
```

### Rôles des Branches

**`main`**
- Branche **protégée** (push direct interdit)
- Code **production-ready**
- Uniquement merge depuis `develop` après validation complète
- Tags de version (v1.0.0, v1.1.0, etc.)

**`develop`**
- Branche de **développement principal**
- Intégration continue des features
- Code testé et reviewé
- Prêt pour fusion dans `main`

**`feature/xxx`**
- Branches de travail des développeurs
- Créées depuis `develop`
- Fusionnées dans `develop` après review
- Format : `feature/ticket-nom-de-la-tache`

---

## 🚀 Workflow de Développement

### 1. Créer une Feature Branch

```bash
# S'assurer d'être sur develop
git checkout develop
git pull origin develop

# Créer la branche feature
git checkout -b feature/sprint1-ticket1-installation
```

### 2. Travailler sur la Feature

```bash
# Faire des changements...
# Coder, tester, etc.

# Committer régulièrement
git add .
git commit -m "feat: add cache service implementation"

# Pusher régulièrement
git push origin feature/sprint1-ticket1-installation
```

### 3. Créer une Pull Request

**Sur GitHub :**
1. Aller sur : https://github.com/belal-allala/ai-marketing-saas-services
2. Cliquer : "Compare & pull request"
3. Sélectionner :
   - **Base :** `develop`
   - **Compare :** `feature/ton-nom`
4. Remplir le template
5. Demander review au Lead Developer

### 4. Code Review

- Lead Developer review le code
- Commentaires demandant des changements
- Faire les changements sur la branche feature
- Pusher à nouveau
- Répondre aux commentaires

### 5. Merge dans Develop

- **NE JAMAIS merger soi-même**
- Attendre l'approbation du Lead Developer
- Le Lead Developer fera le merge
- Supprimer la branche feature après merge

---

## 📋 Convention de Commits

### Format des Messages

```
<type>: <description>

[optional body]

[optional footer]
```

### Types de Commits

| Type | Description | Exemple |
|------|-------------|---------|
| `feat` | Nouvelle fonctionnalité | `feat: add cache service with Redis` |
| `fix` | Correction de bug | `fix: resolve model loading timeout` |
| `docs` | Documentation | `docs: update README with new endpoints` |
| `test` | Tests | `test: add integration tests for API` |
| `refactor` | Refactoring | `refactor: simplify provider initialization` |
| `chore` | Tâche diverse | `chore: update dependencies` |
| `perf` | Performance | `perf: optimize model loading time` |

### Exemples de Bons Commits

```bash
# ✅ BON
feat: add cache service with Redis
- Implement CacheService class
- Add cache hit/miss tracking
- Integrate with API endpoints

fix: resolve model loading timeout issue
- Increase timeout from 30s to 60s
- Add retry logic for failed loads

# ❌ MAUVAIS
update code
fix bug
changes
```

---

## 👥 Workflow par Développeur

### Pour Intisar (Text Gen)

```bash
# 1. Se mettre à jour
cd services/text-gen
git checkout develop
git pull origin develop

# 2. Créer feature branch
git checkout -b feature/sprint1-cache-service

# 3. Coder
# ... (plusieurs heures/jours de travail)

# 4. Committer régulièrement
git add .
git commit -m "feat: implement cache service for text generation"
git push origin feature/sprint1-cache-service

# 5. Continuer à coder
git add .
git commit -m "feat: add cache hit tracking"
git push origin feature/sprint1-cache-service

# 6. Créer PR sur GitHub
# Base : develop
# Compare : feature/sprint1-cache-service

# 7. Attendre review et approbation

# 8. Après merge, supprimer la branche locale
git checkout develop
git pull origin develop
git branch -d feature/sprint1-cache-service
```

### Pour Salma (Image Gen)

```bash
# Même workflow, mais dans image-gen/
cd services/image-gen
# ... même processus
```

---

## 🔄 Synchronisation Quotidienne

### Tous les Matins (9h00)

```bash
# Pull les derniers changements
git checkout develop
git pull origin develop

# Si vous avez déjà une branche feature
git checkout feature/ma-branche
git merge develop
```

### Pendant la Journée

```bash
# Committer souvent (2-3 fois par jour minimum)
git add .
git commit -m "feat: add nouvelle fonctionnalité"
git push origin feature/ma-branche
```

### En Fin de Journée (17h00)

```bash
# Dernier commit et push
git add .
git commit -m "feat: complete xyz feature"
git push origin feature/ma-branche
```

---

## 📊 Suivi pour Scrum Master

### Voir les Commits d'un Développeur

```bash
# Commits d'Intisar (aujourd'hui)
cd services
git log --author="Intisar" --since="yesterday" --oneline

# Commits de Salma (aujourd'hui)
git log --author="Salma" --since="yesterday" --oneline

# Commits de la semaine
git log --author="Intisar" --since="monday" --oneline
```

### Voir les Branches Actives

```bash
# Toutes les branches
git branch -a

# Branches feature
git branch -a | grep feature
```

### Voir les PRs Ouverts

```bash
# Avec GitHub CLI
gh pr list

# Filtrer par auteur
gh pr list --author Intisar
gh pr list --author Salma
```

---

## 🚨 Règles Importantes

### ❌ À NE PAS FAIRE

- ❌ **PUSH DIRECT sur main** (jamais)
- ❌ **PUSH DIRECT sur develop** (sauf autorisation)
- ❌ **MERGER sa propre PR** dans develop
- ❌ **Commits "merge commit"** (utiliser rebase)
- ❌ **Commiter directement sur develop/main**
- ❌ **Branches sans nom descriptif**

### ✅ À FAIRE

- ✅ **Toujours créer une branche feature**
- ✅ **Commettre souvent** (2-3 fois par jour)
- ✅ **Messages de commits clairs**
- ✅ **Créer une PR pour chaque feature**
- ✅ **Demander review avant merge**
- ✅ **Supprimer les branches feature après merge**

---

## 🔧 Commandes Utiles

### Annuler des Changements

```bash
# Annuler les changements non-commités
git checkout -- fichier.py

# Annuler tous les changements non-commités
git reset --hard HEAD

# Annuler le dernier commit (garder les changements)
git reset --soft HEAD~1

# Annuler le dernier commit (supprimer les changements)
git reset --hard HEAD~1
```

### Rebase sur Develop

```bash
# Mettre à jour la branche feature avec develop
git checkout feature/ma-branche
git fetch origin
git rebase origin/develop
```

### Résoudre Conflits

```bash
# Pendant un merge ou rebase
git status
# Éditer les fichiers avec conflits
# Résoudre les conflits
git add fichier_resolu.py
git rebase --continue
# ou
git merge --continue
```

---

## 📈 Bonnes Pratiques

### 1. Branches Courtes

- Une branche = une feature
- Durée de vie : 1-5 jours maximum
- Fusionner dès que terminée

### 2. Commits Fréquents

- Minimum : 2-3 commits par jour
- Idéal : 5-10 commits par jour
- Commits petits et focalisés

### 3. Messages Clairs

```
# ✅ BON
feat: add Redis cache service (53 files changed)
fix: resolve timeout issue in model loading (2 files changed)

# ❌ MAUVAIS
updates (trop vague)
fix bugs (pas spécifique)
```

### 4. Tests Avant Commit

```bash
# Toujours tester avant de committer
pytest
pytest --cov=app
pytest -v
```

---

## 🎯 Workflow Complet - Exemple

### Scénario : Intisar implémente le cache

**Jour 1 (Lundi) :**
```bash
# Matin
git checkout develop
git pull origin develop
git checkout -b feature/sprint2-cache-redis

# Jour
# Coder le service de cache
git add .
git commit -m "feat: add base CacheService class"
git push origin feature/sprint2-cache-redis

# Après-midi
# Continuer à coder
git add .
git commit -m "feat: implement Redis connection"
git push origin feature/sprint2-cache-redis
```

**Jour 2 (Mardi) :**
```bash
# Continuer
git add .
git commit -m "feat: add cache hit tracking"
git push origin feature/sprint2-cache-redis

# Finir la feature
git add .
git commit -m "feat: integrate cache with API endpoints"
git push origin feature/sprint2-cache-redis

# Créer PR sur GitHub
```

**Jour 3 (Mercredi) :**
```bash
# Lead Developer review
# Faire les changements demandés
git add .
git commit -m "fix: resolve edge case in cache expiration"
git push origin feature/sprint2-cache-redis

# Attendre approbation finale
# Lead Developer merge dans develop
```

**Jour 4 (Jeudi) :**
```bash
# Nettoyer
git checkout develop
git pull origin develop
git branch -d feature/sprint2-cache-redis

# Commencer nouvelle feature
git checkout -b feature/sprint2-prompt-enhancement
```

---

## 🆘 Support

### Problèmes Courants

**"Merge conflict"**
```bash
# Voir les conflits
git status
# Ouvrir les fichiers
# Chercher "<<<<<<<"
# Résoudre manuellement
# Sauvegarder
git add fichier.py
git merge --continue
```

**"Permission denied"**
```bash
# Vérifier les permissions GitHub
# Demander au Scrum Master
```

**"Force push needed"**
```bash
# Attention : DANGEREUX
# Ne JAMAIS force push sur main ou develop
# Seulement sur votre propre branche feature
git push origin feature/ma-branche --force
```

---

## 📚 Ressources

- [GitHub Flow](https://guides.github.com/introduction/flow/)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Git Branching](https://www.atlassian.com/git/tutorials/comparing-workflows/gitflow-workflow)

---

**Document créé par :** Senior Software Architect
**Scrum Master :** [Votre Nom]
**Date :** 27 Avril 2026

**Bon développement ! 🚀**
