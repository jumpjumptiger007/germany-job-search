# Germany Job Search

Finde Stellen in Deutschland, prüfe sie anhand deiner bestätigten Berufserfahrung und erstelle Bewerbungen auf Deutsch oder Englisch in einem privaten lokalen Arbeitsbereich.

[English](README.md) | **Deutsch** | [简体中文](README.zh-CN.md)

[Lizenz: MIT](LICENSE) [Version: 1.0.0](docs/release-notes.md) [![CI: main](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml)

- Nutze einen vorhandenen Lebenslauf als private Grundlage für die Stellensuche oder erstelle dein Profil im Gespräch.
- Speichere Stellenlinks, erkenne Dubletten und sieh, welche Anforderungen du mit deiner Erfahrung belegst.
- Entwirf Lebenslauf und Anschreiben, prüfe die PDFs und behalte deine Bewerbungen im Offline-Dashboard im Blick.

## Schnellstart

1. **Skill installieren.** Sende deinem Agenten diese Nachricht und erteile bei Bedarf die Freigabe zur lokalen Einrichtung. Sobald er bestätigt, dass der Skill verfügbar ist, öffne eine neue Codex-Sitzung. Wenn du den Skill in einem Projekt installiert hast, öffne die Sitzung in diesem Projekt.

   > Installiere Germany Job Search von https://github.com/jumpjumptiger007/germany-job-search. Folge der Anleitung zur agentengestützten Einrichtung, richte nach Möglichkeit den PDF-Export ein und prüfe den Skill und die lokalen Werkzeuge. Behalte einen vorhandenen privaten Arbeitsbereich bei.

2. **Profil anlegen.** Ein Lebenslauf ist optional. Sende die folgende Nachricht und nenne auf Nachfrage eine gewünschte Rolle oder einen Ort. Ergänze deine Erfahrungen im Gespräch oder prüfe die Angaben aus einem vorhandenen Lebenslauf in Gruppen.

   > $germany-job-search Hilf mir beim Einstieg in die Stellensuche in Deutschland. Ich habe keinen Lebenslauf.

   Wähle in einer neuen Sitzung den Skill und sage „Setze mein Profil fort“. Falls dein Arbeitsbereich in einem selbst gewählten Ordner liegt, nenne dem Agenten den Ordner. Er zeigt dir, was gespeichert ist, welche Angaben noch zu bestätigen sind und was als Nächstes ansteht.

3. **Stellensuche starten.** Sage „Ich suche hybride Vollzeitstellen in der Datenanalyse in München. Finde passende Anzeigen.“ In einem vorhandenen privaten Arbeitsbereich speichert der Skill geprüfte, offene Stellen aus der engeren Auswahl automatisch, vermeidet Dubletten und aktualisiert das Dashboard. Ohne Arbeitsbereich zeigt er dir die Auswahl im Gespräch und bietet die Einrichtung an. Ohne Webzugriff kannst du den Link und den Anzeigentext einfügen.

## Dein Stellen-Dashboard

Prüfe die neuen Stellen im Dashboard. Mit „Überspringe die zweite und vierte Stelle aus der letzten Auswahlliste“ kannst du mehrere auf einmal aus der aktiven Liste nehmen. Übersprungene Stellen bleiben im Verlauf und behalten ihren Status, wenn sie erneut gefunden werden. Mit „Zeig mir nur die Ergebnisse“ bleibt die Suche eine Vorschau. Deine Einträge und dein Dashboard bleiben unverändert.

Suche nach Rolle oder Ort, filtere nach neuen Stellen oder Bewerbungsstatus und öffne Analysen und Unterlagen direkt im Dashboard. Die Abbildung zeigt einen fiktiven Arbeitsbereich.

In der Aufgabenübersicht siehst du, welche Stellen du prüfen oder bewerten kannst und wo Unterlagen, eine Bewerbung oder eine Rückmeldung anstehen. Über **Sprache** wechselst du zwischen Deutsch und Englisch. Stellen mit hoher Priorität erhalten automatisch eine Bewertung, sobald bestätigte Angaben zu allen Pflichtanforderungen vorliegen. Das Dashboard unterscheidet belegte Lücken von fehlenden Nachweisen. Neue Stellen aus der letzten Suche bleiben beim Aktualisieren markiert.

![Offline-Dashboard mit zwei fiktiven Stellen, Bewertungen und Statusfilter](docs/images/dashboard.webp)

## Lebenslauf-Vorschau

Drei A4-Layouts auf Deutsch oder Englisch. Alle gezeigten Angaben sind frei erfunden.

| Classic | Engineering Resumes | Engineering Classic |
| --- | --- | --- |
| [![Vorschau Classic](docs/images/classic.webp)](docs/images/classic.webp) | [![Vorschau Engineering Resumes](docs/images/engineeringresumes.webp)](docs/images/engineeringresumes.webp) | [![Vorschau Engineering Classic](docs/images/engineeringclassic.webp)](docs/images/engineeringclassic.webp) |

## Beispielanfragen

- „Vergleiche diese Anzeige mit meiner bestätigten Erfahrung und zeige mir, was mir noch fehlt.“
- „Erstelle einen deutschen Lebenslauf und ein Anschreiben für die Münchner Stelle. Zeige mir beide PDFs zur Prüfung.“
- „Ich gebe den gerade gezeigten Lebenslauf und das Anschreiben frei.“
- „Ich habe mich heute beworben. Erfasse das und aktualisiere mein Dashboard.“

## Voraussetzungen und Grenzen

Installation, Profilerstellung und erste Stellensuche wurden mit Codex CLI unter macOS geprüft. Der Agent braucht lokalen Datei- und Befehlszugriff. Webzugriff und Dokumentenlesen hängen vom Host ab. Für PDFs kommt die RenderCV-CLI zum Einsatz. Der separate RenderCV-Skill ist für aufwendige Layoutanpassungen optional. Windows, andere Agent-Hosts, der DOCX-Import und echte Bewerbermanagementsysteme sind noch nicht geprüft.

## Datenschutz und Kontrolle

Profildaten und Bewerbungen bleiben in einem privaten Arbeitsbereich außerhalb von Git. In die Unterlagen fließen nur bestätigte Angaben ein. Du prüfst die PDFs und reichst deine Bewerbungen selbst ein. Dein Host kann Eingaben und Dokumentinhalte an seinen Modellanbieter senden.

## Technische Anleitungen und Mitwirkung

Siehe [manuelle Installation](references/setup.md#manual-codex-setup), [Hilfe bei Installationsproblemen](references/setup.md#troubleshooting), [Arbeitsbereich und Werkzeuge](references/workspace.md), [Layout-Anpassung](references/materials.md), [Validierung](docs/validation.md) und [Versionshinweise](docs/release-notes.md).

Danke an RenderCV, Typst, Career Ops und die Agent-Skills-Community. Siehe [Quellen und Lizenzen](THIRD_PARTY.md), [Mitwirken](CONTRIBUTING.md) und [MIT-Lizenz](LICENSE).
