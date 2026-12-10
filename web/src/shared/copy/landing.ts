export const landingCopy = {
  hero: {
    title: 'Todas as etapas. Uma só pessoa.',
    subtitle:
      'Da primeira menstruação ao pós-menopausa, o Órbita acompanha o seu corpo sem transformar tudo em gravidez.',
    cta: 'Criar minha conta',
    secondaryCta: 'Já tenho conta',
    imageAlt: 'Quatro pessoas de idades e estilos diferentes, abraçadas',
  },
  problem: {
    title: 'Os apps de ciclo foram feitos em torno da gravidez',
    body:
      'Janela fértil e ovulação dominam a tela. Quem tem endometriose ou SOP, quem usa DIU, ' +
      'pessoas trans e quem está na perimenopausa viram exceção. Aí, quando a vida muda, o app deixa de servir.',
  },
  research: {
    title: 'O que a pesquisa mostrou',
    note: 'Pesquisa do Órbita com 23 participantes de perfis diversos.',
    stats: [
      { value: '29 milhões', label: 'de pessoas no Brasil em climatério ou pós-menopausa' },
      { value: '~7 anos', label: 'é o tempo médio até o diagnóstico de endometriose no Brasil' },
      { value: '87%', label: 'dos apps de ciclo analisados compartilham dados com terceiros' },
      { value: '63%', label: 'pararam de usar o app ao mudar de etapa ou de método' },
      { value: '39%', label: 'sentiram que o app não foi feito para elas' },
      { value: '35%', label: 'se autocensuram na hora de registrar' },
      { value: '70%', label: 'querem levar o registro de dor às consultas' },
    ],
  },
  pillars: {
    title: 'Como o Órbita funciona',
    items: [
      {
        title: 'A etapa guia a experiência',
        body: 'Você diz em que etapa está, e a tela inicial, os campos e as previsões acompanham.',
      },
      {
        title: 'Fertilidade é opcional',
        body: 'O módulo começa desligado. Janela fértil só aparece se você ligar.',
      },
      {
        title: 'Registro que vira relatório',
        body: 'Dor, sintomas, humor e medicação viram um relatório claro para levar à consulta.',
      },
      {
        title: 'Privacidade como produto',
        body: 'Sem anúncios, sem venda de dados e sem compartilhamento com terceiros.',
      },
    ],
  },
  report: {
    title: 'Um relatório para a consulta',
    body:
      'Curva de dor, locais mais frequentes, sintomas por fase do ciclo e as medicações que você ' +
      'registrou — em uma página que a profissional de saúde entende em segundos.',
    cta: 'Ver os planos',
  },
  plans: {
    title: 'Planos',
    subtitle: 'Todas as etapas e o registro completo são de graça, sempre.',
    free: {
      name: 'Órbita',
      price: 'Grátis',
      items: [
        'Todas as etapas da vida',
        'Registro diário completo',
        'Insights de ciclo, dor e sintomas',
        'Relatório básico para consulta',
        'Exportar e apagar seus dados',
      ],
    },
    plus: {
      name: 'Órbita Plus',
      // TODO(open-question): preço depende do teste Van Westendorp.
      priceNote: 'por mês',
      items: [
        'Tudo do plano grátis',
        'Relatório completo, sem limite',
        'Insights avançados',
        'Histórico completo',
      ],
      cta: 'Assinar o Plus',
    },
    oneOff: {
      name: 'Relatório avulso',
      items: ['Um relatório completo de um período específico', 'Sem assinatura', 'Não expira'],
      cta: 'Comprar um relatório',
    },
    note: 'Nenhum plano inclui anúncio ou venda de dados. Isso está fora do modelo, para sempre.',
  },
  footer: {
    privacy: 'Privacidade',
    terms: 'Termos de uso',
    plans: 'Planos',
    madeIn: 'Feito no Brasil, em português.',
  },
} as const
