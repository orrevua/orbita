export const dailyLogCopy = {
  title: 'Registro do dia',
  todayTitle: 'Como você está hoje?',
  pastTitle: 'Como você estava?',
  save: 'Salvar registro',
  saved: 'Registro salvo',
  closeWithoutSaving: 'Fechar sem salvar',
  edit: 'Editar registro',
  create: 'Registrar este dia',
  newCycle: 'Começamos um novo ciclo a partir deste dia.',
  bleeding: {
    legend: 'Fluxo menstrual',
    hint: 'Escolha um',
    options: {
      none: 'Sem fluxo',
      spotting: 'Manchas',
      light: 'Leve',
      medium: 'Regular',
      heavy: 'Intenso',
    },
  },
  pain: {
    legend: 'Intensidade da dor, de 0 a 10',
    clear: 'Limpar a dor',
    levels: [
      'Sem dor',
      'Quase nada',
      'Bem leve',
      'Leve',
      'Leve, mas incomoda',
      'Moderada',
      'Moderada e constante',
      'Forte',
      'Muito forte',
      'Quase insuportável',
      'Pior dor possível',
    ],
    locations: { legend: 'Onde dói', hint: 'Escolha quantos quiser' },
  },
  symptoms: {
    legend: 'Sintomas',
    hint: 'Escolha quantos quiser',
    empty: 'Sem sintomas no catálogo da sua etapa.',
  },
  mood: {
    legend: 'Humor',
    hint: 'Escolha um',
    options: {
      calma: 'Tranquila',
      animada: 'Animada',
      irritada: 'Irritada',
      triste: 'Triste',
      ansiosa: 'Ansiosa',
      oscilante: 'Oscilante',
    },
  },
  energy: {
    legend: 'Sua energia',
    levels: ['Muito baixa', 'Baixa', 'Na média', 'Alta', 'Muito alta'],
  },
  libido: { legend: 'Libido', levels: ['Muito baixa', 'Baixa', 'Na média', 'Alta', 'Muito alta'] },
  sleep: {
    legend: 'Sono',
    hoursLabel: 'Horas de sono',
    qualityLegend: 'Como foi o sono',
    qualityLevels: ['Muito ruim', 'Ruim', 'Na média', 'Bom', 'Muito bom'],
  },
  medications: {
    legend: 'Medicação ou remédio tomado',
    nameLabel: 'Nome',
    notePlaceholder: 'Observação (opcional)',
    add: 'Adicionar medicação',
    remove: 'Remover',
  },
  notes: {
    legend: 'Notas',
    hint: 'Fica criptografado. Só você lê.',
    placeholder: 'O que você quiser lembrar sobre hoje',
  },
} as const

export const todayCopy = {
  greeting: 'Seu corpo, seu ritmo.',
  cycleDay: 'Dia do ciclo',
  nextPeriod: 'Próxima menstruação',
  noPrediction: 'Sem previsão nesta etapa',
  registerDay: 'Registrar meu dia',
  editDay: 'Editar o registro de hoje',
  confidence: {
    low: 'Estimativa com margem larga: ainda estamos aprendendo com seus registros.',
    medium: 'Estimativa com margem média, porque seus ciclos variam.',
    high: 'Estimativa com base em ciclos parecidos entre si.',
  },
  phases: {
    menstrual: 'Fase menstrual',
    follicular: 'Fase folicular',
    ovulatory: 'Fase ovulatória',
    luteal: 'Fase lútea',
  },
  fertility: { window: 'Janela fértil estimada', ovulation: 'Ovulação estimada' },
  monthsSinceLastPeriod: 'meses desde a última menstruação',
  notices: {
    primeiros_ciclos_irregularidade_esperada:
      'Nos primeiros anos, é esperado que os ciclos variem bastante. Nada aqui é sinal de problema.',
    menopausa_sangramento:
      'Você registrou sangramento depois da menopausa. Vale conversar com uma profissional de saúde para avaliar.',
    ciclo_fora_da_faixa:
      'Alguns ciclos ficaram fora da faixa de 21 a 45 dias. Pode ser normal, e também é um bom assunto para a próxima consulta.',
    perimenopausa_variabilidade:
      'Seus ciclos estão variando bastante, o que é comum na perimenopausa.',
  },
  focus: {
    aprender: 'Registrar hoje ajuda a reconhecer o que se repete no seu corpo.',
    ciclo: 'Registrar hoje ajuda a reconhecer o que se repete nos seus ciclos.',
    registro: 'Registrar hoje ajuda a montar seu histórico para a próxima consulta.',
    sintomas: 'Registrar sintomas hoje ajuda a ver o que muda ao longo das semanas.',
  },
} as const

export const calendarCopy = {
  title: 'Registros',
  subtitle: 'Seu histórico, um dia de cada vez.',
  legend: {
    period: 'Menstruação',
    prediction: 'Previsão',
    logged: 'Com registro',
    fertile: 'Janela fértil',
  },
  previousMonth: 'Mês anterior',
  nextMonth: 'Próximo mês',
  recent: 'Registros recentes',
  empty: 'Nenhum registro neste mês. Toque em um dia para começar.',
  addLog: 'Adicionar registro',
  weekdays: ['D', 'S', 'T', 'Q', 'Q', 'S', 'S'],
  weekdaysLong: ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'],
  noFlow: 'sem fluxo',
  noPain: 'sem dor',
  painOf: (level: number) => `dor ${level}/10`,
  energyLabel: (label: string) => `energia ${label}`,
} as const
