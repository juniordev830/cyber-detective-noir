# Engenharia reversa e estudo — Cyber Detective Noir

## Objetivo e fluxo

Jogo de investigação com pistas e suspeitos fictícios. investigation.py mantém a descoberta de pistas, casebook.py gerencia casos e scripts/case_rules.gd liga as condições da investigação à versão visual. A cena integra mouse, toque e atalhos de teclado ao mesmo fluxo de seleção; pistas coletadas podem ser relidas antes da acusação, e os botões de dica e reinício são acionáveis sem teclado. O reinício de uma investigação ativa passa por uma confirmação modal que não altera as pistas ou a mensagem anterior até ser confirmada. Cancelar mantém o estado; eventos de ponteiro emulados pelo motor são ignorados para que um toque não acione duas ações.

**Tecnologias identificadas** · Python, GDScript, Godot.

**Revisão de referência** · `fbb8f3ae1995` e incremento de confirmação de reinício.

## Mapa do código

| Caminho | Papel de leitura | Símbolos selecionados |
| --- | --- | --- |
| [case_report.py](../case_report.py) | Implementação | `summary`, `load_case` |
| [casebook.py](../casebook.py) | Implementação | `Suspect`, `Suspect.__post_init__`, `CaseFile`, `CaseFile.__post_init__`, `CaseFile.available_suspects`, `CaseFile.exonerated_suspects`, `CaseFile.inspect`, `CaseFile.can_accuse`, `CaseFile.accuse` |
| [save_io.py](../save_io.py) | Validação de armazenamento | `read_json`, `save_transaction` |
| [detective_cli.py](../detective_cli.py) | Implementação | `run`, `main` |
| [investigation.py](../investigation.py) | Implementação | `_text`, `Clue`, `Clue.__post_init__`, `Investigation`, `Investigation.__post_init__`, `Investigation.available_at`, `Investigation.available_locations`, `Investigation.inspect`, `Investigation.retract` |
| [scripts/case_rules.gd](../scripts/case_rules.gd) | Implementação | `found_count`, `can_accuse`, `verdict`, `next_hint`, `missing_count` |
| [scripts/detective.gd](../scripts/detective.gd) | Implementação | `_process`, `_unhandled_input`, `_inspect`, `_hint`, `_request_restart`, `_draw`, `_draw_city`, `_draw_text` |
| [scenes/main.tscn](../scenes/main.tscn) | Cena Godot versionada | — |

## Configuração e referências

Ambiente e dependências: [project.godot](../project.godot).

## Roteiro de estudo e desenvolvimento

1. Comece pelo fluxo descrito acima e localize seus pontos de entrada no mapa. Acompanhe uma entrada válida até a transformação ou a resposta.
2. Abra um teste relacionado ao fluxo e descreva qual regra ele protege. Compare o tratamento esperado para entradas válidas, inválidas e nos limites.
3. Ao adicionar uma regra, determine qual módulo controla o dado e cubra o caso nesse nível. Em seguida, confira o efeito no comando, na API ou na interface de entrada.

**Pergunta de entrevista**

Como evitar que uma acusação ignore o estado das pistas já descobertas?

## Testes versionados

Arquivos para começar a leitura dos cenários de teste: [test_case_report.py](../test_case_report.py), [test_casebook.py](../test_casebook.py), [test_detective_cli.py](../test_detective_cli.py), [test_investigation.py](../test_investigation.py), [test_investigation_extended.py](../test_investigation_extended.py), [tests/test_case_rules.gd](../tests/test_case_rules.gd), [test_save_integrity.py](../test_save_integrity.py), [tests/test_scene_flow.gd](../tests/test_scene_flow.gd) e [test_source_release.py](../test_source_release.py).

Os comandos e versões de runtime usados no CI ficam em [.github/workflows/ci.yml](../.github/workflows/ci.yml), [.github/workflows/python-investigation.yml](../.github/workflows/python-investigation.yml).

[Voltar ao README](../README.md).
