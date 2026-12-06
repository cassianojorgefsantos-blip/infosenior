"""Conteúdo das seções do InfoSênior (Documentos, Entretenimento, Saúde)."""

SECOES = {
    'documentos': {
        'titulo': 'Documentos',
        'destaque': 'sem fila e sem susto',
        'resumo': 'Os documentos e serviços que mais aparecem no dia a dia, explicados em português simples.',
        'imagem': 'images/documentos-pilha.jpg',
        'itens': [
            {
                'titulo': 'Conta gov.br',
                'texto': 'É a porta de entrada para quase todos os serviços do governo pela internet: INSS, '
                         'Carteira de Trabalho Digital, CNH e muito mais. Crie a sua com o CPF no site ou no '
                         'aplicativo gov.br. Peça ajuda a alguém de confiança e nunca passe sua senha por telefone.',
            },
            {
                'titulo': 'Meu INSS',
                'texto': 'No aplicativo ou no site Meu INSS você consulta extrato de pagamento, pede declarações '
                         'e acompanha pedidos. Também dá para ligar no 135, de segunda a sábado.',
            },
            {
                'titulo': 'Prova de vida',
                'texto': 'Hoje a prova de vida do INSS é feita pelo próprio governo, cruzando informações como '
                         'vacinação, consultas e empréstimos. Na maioria dos casos você não precisa ir ao banco. '
                         'Desconfie de quem ligar pedindo dados para "fazer a prova de vida".',
            },
            {
                'titulo': 'Carteira da Pessoa Idosa',
                'texto': 'Para quem tem 60 anos ou mais e renda individual de até dois salários mínimos. Garante '
                         'vagas gratuitas ou com desconto em viagens interestaduais de ônibus, trem e barco. '
                         'É emitida pelo CRAS da sua cidade ou pela internet.',
            },
        ],
    },
    'entretenimento': {
        'titulo': 'Entretenimento',
        'destaque': 'porque viver bem é viver junto',
        'resumo': 'Ideias para ocupar o tempo com o que faz bem: gente, movimento e cultura.',
        'imagem': 'images/lazer-parque.jpg',
        'itens': [
            {
                'titulo': 'Meia-entrada',
                'texto': 'O Estatuto da Pessoa Idosa garante meia-entrada a partir dos 60 anos em cinemas, '
                         'teatros, shows e eventos esportivos. Basta apresentar um documento com foto.',
            },
            {
                'titulo': 'Centros de convivência',
                'texto': 'Muitas prefeituras mantêm centros de convivência com dança, artesanato, coral e '
                         'passeios. Procure o CRAS ou a secretaria de assistência social do seu bairro.',
            },
            {
                'titulo': 'Atividade física',
                'texto': 'Caminhada, hidroginástica e alongamento ajudam o equilíbrio e o humor. Praças e '
                         'academias ao ar livre costumam ter turmas gratuitas com orientação.',
            },
            {
                'titulo': 'Aprender algo novo',
                'texto': 'Universidades abertas à terceira idade oferecem cursos de idiomas, informática, '
                         'história e arte. Aprender mantém a cabeça ativa e rende boas amizades.',
            },
        ],
    },
    'saude': {
        'titulo': 'Saúde',
        'destaque': 'cuidar antes de precisar',
        'resumo': 'Serviços do SUS e telefones úteis para ter sempre à mão.',
        'imagem': 'images/saude-alimentacao.jpg',
        'itens': [
            {
                'titulo': 'Telefones importantes',
                'texto': 'SAMU: 192. Bombeiros: 190 e 193. Disque Saúde: 136. Deixe esses números anotados '
                         'perto do telefone e salvos no celular.',
            },
            {
                'titulo': 'Farmácia Popular',
                'texto': 'Remédios para pressão alta, diabetes e asma saem de graça nas farmácias '
                         'credenciadas. Leve receita médica válida, documento com foto e CPF.',
            },
            {
                'titulo': 'Vacinas em dia',
                'texto': 'A vacina da gripe é aplicada todo ano nas campanhas do SUS, com prioridade para quem '
                         'tem 60 anos ou mais. Leve sua caderneta ao posto de saúde mais próximo.',
            },
            {
                'titulo': 'Posto de saúde',
                'texto': 'A Unidade Básica de Saúde (UBS) do seu bairro é o primeiro lugar para consultas, '
                         'exames de rotina e acompanhamento de pressão e glicose.',
            },
        ],
    },
}
