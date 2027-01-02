Table3: VariationsontheTransformerarchitecture. Unlistedvaluesareidenticaltothoseofthebase
model. AllmetricsareontheEnglish-to-Germantranslationdevelopmentset,newstest2013. Listed
perplexitiesareper-wordpiece,accordingtoourbyte-pairencoding,andshouldnotbecomparedto
per-wordperplexities.

- train N d d h d d P ϵ model ff k v drop ls steps: 6 512 2048 8 64 64 0.1 0.1 100K
- train N d d h d d P ϵ model ff k v drop ls steps: 1 512 512 4 128 128 16 32 32 32 16 16
- train N d d h d d P ϵ model ff k v drop ls steps: 16 32
- train N d d h d d P ϵ model ff k v drop ls steps: 2 4 8 256 32 32 1024 128 128 1024 4096
- train N d d h d d P ϵ model ff k v drop ls steps: 0.0 0.2 0.0 0.2
- train N d d h d d P ϵ model ff k v drop ls steps: positionalembeddinginsteadofsinusoids
- train N d d h d d P ϵ model ff k v drop ls steps: 6 1024 4096 16 0.3 300K

developmentset,newstest2013. Weusedbeamsearchasdescribedintheprevioussection,butno
checkpointaveraging. WepresenttheseresultsinTable3.
InTable3rows(A),wevarythenumberofattentionheadsandtheattentionkeyandvaluedimensions,
keeping the amount of computation constant, as described in Section 3.2.2. While single-head
attentionis0.9BLEUworsethanthebestsetting,qualityalsodropsoffwithtoomanyheads.
InTable3rows(B),weobservethatreducingtheattentionkeysized hurtsmodelquality. This
k
suggests that determining compatibility is not easy and that a more sophisticated compatibility
functionthandotproductmaybebeneficial. Wefurtherobserveinrows(C)and(D)that,asexpected,
biggermodelsarebetter,anddropoutisveryhelpfulinavoidingover-fitting.Inrow(E)wereplaceour
sinusoidalpositionalencodingwithlearnedpositionalembeddings[9],andobservenearlyidentical
resultstothebasemodel.
6.3 EnglishConstituencyParsing
ToevaluateiftheTransformercangeneralizetoothertasksweperformedexperimentsonEnglish
constituencyparsing. Thistaskpresentsspecificchallenges: theoutputissubjecttostrongstructural
constraints and is significantly longer than the input. Furthermore, RNN sequence-to-sequence
modelshavenotbeenabletoattainstate-of-the-artresultsinsmall-dataregimes[37].
Wetraineda4-layertransformerwithd =1024ontheWallStreetJournal(WSJ)portionofthe
model
PennTreebank[25],about40Ktrainingsentences. Wealsotraineditinasemi-supervisedsetting,
usingthelargerhigh-confidenceandBerkleyParsercorporafromwithapproximately17Msentences
[37]. Weusedavocabularyof16KtokensfortheWSJonlysettingandavocabularyof32Ktokens
forthesemi-supervisedsetting.
Weperformedonlyasmallnumberofexperimentstoselectthedropout,bothattentionandresidual
(section5.4),learningratesandbeamsizeontheSection22developmentset,allotherparameters
remained unchanged from the English-to-German base translation model. During inference, we
9