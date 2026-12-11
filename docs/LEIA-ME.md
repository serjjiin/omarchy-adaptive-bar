# Barra adaptativa para Omarchy

Uma personalização da barra nativa para aproveitar telas pequenas: três ilhas arredondadas, ocultação automática, ilha temporária das áreas e indicadores compactos de RAM, CPU e temperatura.

## Como funciona

- **Área vazia ou janelas flutuantes pequenas:** as três ilhas ficam visíveis.
- **Janela ocupando a tela ou várias organizadas:** a barra se esconde.
- **Mouse encostado na borda por 130 ms:** revela a barra sobre as janelas.
- **Mouse fora:** espera 800 ms antes de esconder.
- **Troca de área:** mostra só a ilha das áreas por 2 segundos. Ela continua clicável.
- **Menu aberto:** mantém a barra disponível.
- **Tela cheia real, bloqueio ou ocultação manual:** têm prioridade.

Não reserva espaço na tela e não redimensiona janelas ao aparecer. Os menus, painéis, atalhos e widgets continuam sendo os do Omarchy. O fundo das ilhas é sólido e segue o tema.

A ilha central se centraliza como um conjunto, incluindo os módulos arrastados para antes ou depois do relógio. Ao soltar, ajusta sua posição com animação de 180 ms. Durante o arrastar, o alvo permanece estável. A preferência do sistema por animações desativadas é respeitada. As ilhas laterais continuam alinhadas às bordas.

## Instalar e voltar atrás

Compatibilidade testada: **Omarchy 4.6.1**, instalado em `/usr/share/omarchy`. Use o usuário da sessão gráfica, sem sudo:

```bash
git clone https://github.com/serjjiin/omarchy-adaptive-bar.git
cd omarchy-adaptive-bar
./install.sh
```

O instalador salva os arquivos afetados antes de alterar qualquer coisa. O caminho do backup aparece no terminal. Para instalar só a barra, use `./install.sh --without-metrics`.

Para apenas desativar a barra adaptativa:

```bash
omarchy bar reset
```

Para restaurar o estado exato guardado pelo instalador:

```bash
python3 scripts/manage.py restore --backup /caminho/mostrado/pelo/instalador
```

A restauração salva o estado atual antes e substitui a configuração dos widgets pela versão do backup. Não instala pacotes nem altera driver, kernel ou hardware.

## Indicadores

Os três indicadores ficam na ilha direita. A largura fixa evita que os outros botões se movam a cada leitura. Passar o mouse mostra os detalhes; clicar abre o `btop`.

- **RAM:** usada em GiB, calculada descontando `MemAvailable` do total. A memória recuperável de cache não vira um alarme falso.
- **CPU:** porcentagem média do intervalo, normalmente 5 segundos. Uma CPU ocupada durante um trabalho fica com cor normal.
- **Temperatura:** sensor da CPU reconhecido automaticamente. Não usa a temperatura da GPU, do SSD ou da bateria como substituta.

A leitura é compartilhada entre monitores e ocorre a cada 5 segundos, inclusive com a barra escondida. Não executa comandos a cada atualização e não consulta a internet. A descoberta do sensor executa Python uma vez ao carregar o plugin. Se não houver sensor compatível, mostra `—`.

RAM em pelo menos 90% ou CPU em pelo menos 85 °C por três leituras recebem destaque. São avisos visuais; não alteram a refrigeração nem representam o limite de segurança de cada processador.

## Limites conhecidos

O complemento depende de APIs internas da barra nativa. Uma atualização do Omarchy pode exigir adaptação. Foi testado numa tela 1920×1080 com escala 1,25; HDMI físico, rotação e barra vertical ainda precisam de validação em mais máquinas.

Este é um projeto independente. Veja o [README principal](../README.md), a [arquitetura](ARCHITECTURE.md) e o [roteiro de testes](TESTING.md).
