# Вопрос математикам и логикам: может ли предсказатель вырасти из простого закона?

*Автор идеи — WERASAIMON (Science W). Самая короткая строгая постановка — [идеальный оракул](PREPLEXION_oracle.md), §7. Точные определения — в [строгой версии первой редакции](original/PREPLEXION_hypothesis_strict.md) и в [вероятностной редакции](PREPLEXION_hypothesis_strict.md). Английский текст для публикации — в §6.*

## 1. Идея в шести фразах

1. **Интеллект — это предсказание, которое постоянно исправляет себя.** Система по опыту прошлого предсказывает следствие текущего сигнала, сверяет прогноз с исходом и исправляется.
2. **Исправления улучшают одно число.** Это ошибка прогноза: её уменьшают. Или вероятность достичь цели: её увеличивают.
3. **У ошибки есть дно.** Его задаёт случайность мира. Ниже дна не опустится никто.
4. **«Алгоритм бога»** — агент, чья ошибка лежит на дне при данных правилах. Название — аналогия с кратчайшим решением кубика Рубика.
5. **Гипотеза.** Такой агент может сам вырасти из конечного семени при неизменном простом законе. Память, модель мира и действия не задаются извне.
6. **Фундаментальный вопрос.** Может быть, интеллект — это порядок против энтропии, оплаченный памятью? Тогда что станет с интеллектом, если обратить время? Этому посвящён вопрос В9.

## 2. Постановка

**Мир.** Решётка $\mathbb Z^2$, правило Конвея B3/S23. После каждого шага каждая клетка независимо инвертируется с вероятностью $\varepsilon\in[0,1/2]$.

**Задача.** Задача — конечное окно $W$, закон $\mu$ начального заполнения окна, цель $G$ и срок $T$. Агент — конфигурация вне окна. $V_{\mathcal T}(a)$ — вероятность, что состояние окна хотя бы раз до шага $T$ попадёт в $G$. Класс $\mathfrak T_k$ состоит из всех задач с окном $k\times k$, $T\le k$ и $\mu$, равномерным на подмножестве. Класс конечен.

**Алгоритм бога.** $\mathrm{Opt}_{\mathfrak T_k}$ — наибольшее значение $\min_{\mathcal T\in\mathfrak T_k}V_{\mathcal T}(a)$ по всем агентам. По световому конусу оно достигается на конечной конфигурации радиуса $k$ вокруг окна: лемма 1 первой редакции.

**Выращенный агент.** Конечное семя $P$ развивается $\tau$ шагов. Затем окно ставится в позицию $r$ и перезаписывается. Всё, что выросло вне окна, — агент $a_P(\tau,r)$.

**Главный вопрос** (первая редакция, §6):

$$
\exists P\ \ \forall k\ \ \forall\delta>0\ \ \exists\tau,r:\quad
\min_{\mathcal T\in\mathfrak T_k}V_{\mathcal T}\bigl(a_P(\tau,r)\bigr)\ \ge\ \mathrm{Opt}_{\mathfrak T_k}-\delta\ ?
$$

**Вероятностная редакция** (H1, §4). Здесь проверяется способность учиться. Семя получает историю наблюдений и называет вероятность скрытого исхода новой клетки. Потеря Брайера должна стремиться к байесовскому риску $B_{2k}$ — дну ошибки при данном опыте. Пустое поле не должно давать того же выигрыша.

## 3. На какие теории опирается вопрос

| Теория | Что даёт гипотезе | Источник |
|---|---|---|
| Универсальность «Жизни» | Агентом может быть любой компьютер | Berlekamp, Conway, Guy 1982; Rendell 2016 |
| Самовоспроизведение, универсальный конструктор | Семя может строить другие узоры | von Neumann 1966; LifeWiki: Gemini, 0E0P |
| Сады Эдема | Некоторые узоры нельзя получить никаким процессом | Moore 1962; Myhill 1963 |
| Индукция Соломонова, AIXI | Идеальный предсказатель существует, но невычислим | Solomonoff 1964; Hutter 2005 |
| Предел элегантной теории предсказания | Сильный предсказатель сложен, его силу с некоторого уровня нельзя доказать | Legg 2006; Chaitin 1974 |
| Универсальный поиск | Цена времени у оптимального решателя | Levin 1973; Hutter 2002 |
| Хороший регулятор, принцип внутренней модели | Почему лучший агент обязан содержать модель мира (H2) | Conant, Ashby 1970; Francis, Wonham 1976 |
| Надёжность из ненадёжных элементов | Иерархия против шума (H3) | von Neumann 1956; Toom 1980; Gács 2001 |
| Встроенный агент | Агент — часть мира, который предсказывает | Orseau, Ring 2012; Demski, Garrabrant 2019; Wolpert 2008 |
| Неразрешимость, неполнота | Что нельзя вычислить и доказать | Turing 1936; Gödel 1931; Rice 1953; Löb 1955 |
| Самоулучшающийся решатель | Исправление себя с доказательством пользы | Schmidhuber 2007 |
| Упреждающие системы | Система с предсказательной моделью себя и среды действует сейчас по прогнозу; язык категорий | Rosen 1985 |
| Энтропия как функтор | Энтропия — единственная функториальная мера потери информации | Baez, Fritz, Leinster 2011 |
| Предсказательный мозг | Мотивация определения, но не доказательство | Friston 2010 |
| Демон Максвелла, принцип Ландауэра | Знание позволяет уменьшить энтропию, стирание памяти оплачивается теплом | Szilard 1929; Landauer 1961; Bennett 1982; Bérut и др. 2012 |
| Жизнь как отрицательная энтропия | Живое удерживает порядок за счёт среды | Schrödinger 1944 |
| Термодинамика предсказания | Непредсказательная память — это потерянная работа | Still, Sivak, Bell, Crooks 2012 |
| Предсказательная информация | Сколько прошлое говорит о будущем | Bialek, Nemenman, Tishby 2001; Crutchfield, Young 1989 |
| Стрела времени и память | Память записывает только прошлое — сторону низкой энтропии | Hawking 1988; Albert 2000; Wolpert 1992; Mlodinow, Brun 2014 |
| Интеллект как рост будущей энтропии | Противоположная гипотеза: агент максимизирует число доступных будущих | Wissner-Gross, Freer 2013; England 2013 |
| Нарушение симметрии | Порядок — подгруппа симметрий хаоса, выбор состояния — память | Landau 1937; Anderson 1972 |
| Обратимые клеточные автоматы | Мир, в котором время действительно можно обратить | Toffoli, Margolus 1987 |

## 4. Вопросы

Каждый вопрос можно задать отдельно.

**В1. Новизна.** Сформулирован ли главный вопрос или эквивалентный ему в литературе? Ближе всего к нему встроенный агент Орсо и Ринга, но там агент задан, а не выращен. Отличие нашей постановки: фиксированный закон, который не проектировался под задачу, и конечное семя.

**В2. Без шума ($\varepsilon=0$) — не сводится ли H1 к конструируемости?** Возможное доказательство выглядит так. Семя содержит универсальный компьютер и конструктор. Для $k=1,2,\dots$ оно перебором находит оптимальную конфигурацию для $\mathfrak T_k$ (это конечная задача) и строит её вдали, в позиции $r_k$. При $\varepsilon=0$ и конечном $\mu$ значения $V$ кратны $1/|\operatorname{supp}\mu|$, поэтому при малом $\delta$ нужен ровно оптимум. Тогда H1 верна, если для каждого $k$ найдётся оптимальный агент, удовлетворяющий трём условиям:
- он не содержит сада Эдема;
- его строит конструктор;
- мусор конструктора остаётся дальше радиуса $k$ от окна.

Вопросы к сообществу. Известно ли, что любой конечный узор с предшественником строится столкновениями планеров? Есть ли класс задач, где все оптимальные агенты содержат сад Эдема? Если такой класс есть, H1 ложна. Если описанная конструкция работает, H1 без шума решается перебором и не требует обучения. Поэтому вероятностная редакция требует прогноза по опыту, предъявленному в момент проверки.

**В3. Шум.** Выживает ли в B3/S23 с независимым шумом малой интенсивности $\varepsilon>0$ хоть один нетривиальный узор? Возможны ли внутри фиксированного B3/S23 устойчивая память и вычисление в духе Тоома и Гача? У них правило строится специально. Если при любом $\varepsilon>0$ любой конечный узор почти наверное распадается, шумная H1 ложна.

**В4. Логический статус.** Для фиксированного $P$ и рационального $\varepsilon$ величина $V$ — конечная вычислимая сумма. Тогда утверждение «$P$ удовлетворяет главному вопросу» имеет форму $\Pi_2$, а сам главный вопрос — форму $\Sigma_3$.
- Верно ли, что множество таких семян $\Pi_2$-полно? По духу теоремы Райса это ожидаемо: семя может уничтожить себя, если остановится заданная машина Тьюринга.
- Может ли главный вопрос оказаться независимым от ZFC?
- Верно ли, что все препятствия неразрешимости лежат только «на бесконечности», в кванторе $\forall k$? При каждом конечном $k$ оптимум вычислим, так что предел вычислимости AIXI здесь не возникает.

**В5. Модель мира (H2).** Для вероятностной редакции доказано, что память обязана нести линейное по $k$ число бит о скрытых закономерностях. Есть ли строгий вариант теоремы Конанта — Эшби или принципа внутренней модели, который требует большего: не просто информации, а структуры симулятора? Как изменится граница при коррелированных признаках?

**В6. Иерархия против шума (H3).** Известны ли теоремы о необходимости иерархической организации для надёжного вычисления в двумерных шумных клеточных автоматах? Нас интересует именно вычисление, а не хранение бита: у Тоома хранение без иерархии. Или иерархия Гача — только удобная конструкция?

**В7. Цена времени (H4).** Универсальный поиск Левина оптимален с точностью до множителя. Свет проходит одну клетку за шаг, и это даёт нижнюю границу $\Omega(k^2)$ для нашей геометрии. Можно ли приблизиться к ней с множителем $\log^c k$?

**В8. Свободный вопрос, физика.** В нашей Вселенной сигнал не успевает пробежать её целиком. Совместимо ли это с существованием предсказателей, которые на разных масштабах строят вероятностные модели самой системы? Ограничения: Wolpert 2008, Lloyd 2002.

**В9. Интеллект и энтропия — фундаментальный вопрос.** Первая часть — гипотеза. Интеллект — это память, которая уменьшает неопределённость будущего, а мир оплачивает это ростом энтропии. Вторая часть — вопрос: что будет с интеллектом, если обратить время?

Уже известно четыре вещи:
- **Мера ошибки здесь — энтропия.** При логарифмической потере наименьшая средняя ошибка в точности равна условной энтропии исхода при данной памяти, $H(Y\mid M)$. Тогда «дно ошибки» из §1 — это энтропия мира, которую память не может снять, а интеллект уменьшает именно эту энтропию. Сама рукопись использует потерю Брайера, но вопрос удобнее ставить в энтропийной мере.
- **Знание оплачивается.** Демон Максвелла уменьшает энтропию газа своим знанием. Плата приходит позже: при стирании памяти выделяется не меньше $kT\ln2$ тепла на бит (Szilard, Landauer, Bennett). Порядок покупается памятью, а память — теплом. В целом интеллект не уменьшает энтропию мира, а производит её. Он поддерживает местный порядок, как водяное колесо, которое крутится только на течении реки.
- **Хорошая память экономна.** Still и соавторы (2012) доказали: та часть памяти системы, которая не помогает предсказывать, равна рассеянной впустую работе. Самая экономная память хранит только предсказательное. Это близко к определению из §1.
- **Память смотрит только в прошлое.** Записи существуют о стороне низкой энтропии. Психологическая стрела времени совпадает с термодинамической (Hawking, Mlodinow и Brun). Если обратить время, интеллект не станет энтропией. Он развернётся вместе с ней: «прошлым» для него опять будет сторона низкой энтропии. В обращённом мире ум «предсказывал» бы туда, где энтропия ниже, то есть вспоминал бы.

Вопросы к сообществу:
1. **Где ставить вопрос об обращении времени.** В B3/S23 стрела времени встроена в само правило. Оно склеивает разные состояния и имеет сады Эдема, поэтому обратная динамика не определена. Корректно ставить вопрос в обратимом автомате, например Critters (Toffoli, Margolus). Верно ли там, что выращенный предсказатель может работать только в направлении роста грубой энтропии? Есть ли для клеточных автоматов теорема в духе Mlodinow — Brun?
2. **Цена ума.** Пусть агент выращен внутри автомата и приближается к дну ошибки. Обязан ли он стирать информацию со скоростью, связанной с тем, сколько энтропии $H(Y\mid M)$ он снимает? Есть ли для такого агента граница в духе Ландауэра и Still?
3. **Шум как температура.** При $\varepsilon=1/2$ мир в равновесии: максимум энтропии, прогноз невозможен (это доказано в вероятностной редакции). Есть ли критическая интенсивность шума, выше которой никакое семя не создаёт предсказательной информации? Это был бы фазовый переход «мир без ума → мир с умом».
4. **Две противоположные гипотезы.** По Фристону, агент минимизирует неожиданность — энтропию своих наблюдений. По Висснер-Гроссу, он максимизирует энтропию доступных будущих путей. Совместимы ли обе с определением «агент на дне ошибки» и какая из них следует из него?
5. **Порядок как нарушенная симметрия.** По Ландау группа симметрий упорядоченной фазы — подгруппа $H$ группы $G$ беспорядочной фазы. Выбор одного из $[G:H]$ равноправных состояний хранит $\log_2[G:H]$ бит. Можно ли измерять память выращенного агента индексом подгруппы симметрий, которую он нарушает? Связана ли устойчивость этой памяти к шуму с тем, какую симметрию нарушает агент: дискретную или непрерывную, локальную или глобальную?

## 5. Куда отправить

| Площадка | Вопросы |
|---|---|
| [MathOverflow](https://mathoverflow.net) — один вопрос на пост, английский | В2, В3, В4 |
| [Theoretical Computer Science SE](https://cstheory.stackexchange.com) | В4, В6, В7 |
| [Форум ConwayLife](https://conwaylife.com/forums) — конструкции в «Жизни» | В2 (конструируемость), В3 |
| [Alignment Forum](https://www.alignmentforum.org) — встроенный агент | В1, В5 |
| [Physics SE](https://physics.stackexchange.com) — термодинамика информации, стрела времени | В9 |

## 6. English version for posting

**Title:** Can a finite seed in Conway's Life grow into a near-Bayes-optimal predictor?

Fix Conway's Life (B3/S23) on $\mathbb Z^2$, optionally with i.i.d. bit flips of rate $\varepsilon$ after each step. A *task* is a finite window $W$, a law $\mu$ for its initial contents, a goal set $G$ and a horizon $T$. An *agent* is any configuration outside $W$, and $V_{\mathcal T}(a)$ is the probability that the window enters $G$ by time $T$. For the finite class $\mathfrak T_k$ ($k\times k$ windows, $T\le k$, uniform $\mu$) the optimum $\mathrm{Opt}_{\mathfrak T_k}$ exists, since only the light cone matters. A finite seed $P$ evolves for $\tau$ steps. Then the window is placed at offset $r$ and overwritten, and the rest becomes the agent $a_P(\tau,r)$.

**Question.** Is there a seed $P$ such that for every $k$ and $\delta>0$ there are $\tau,r$ with $\min_{\mathcal T\in\mathfrak T_k}V_{\mathcal T}(a_P(\tau,r))\ge\mathrm{Opt}_{\mathfrak T_k}-\delta$?

Sub-questions:
1. For $\varepsilon=0$, does this reduce to constructibility? A universal constructor could enumerate the optimal agents for each $k$ and build them. The obstacles are Garden-of-Eden patterns and construction debris inside the light cone. Is every finite pattern that has a predecessor glider-constructible?
2. For $\varepsilon>0$, does any nontrivial pattern survive in noisy B3/S23? Is Toom- or Gács-style fault tolerance possible inside this fixed rule?
3. For fixed $P$ and rational $\varepsilon$ the statement is $\Pi_2$. Is the set of such seeds $\Pi_2$-complete? Could the existence claim ($\Sigma_3$) be independent of ZFC?
4. Has this, or an equivalent, been studied? The closest we know is Orseau–Ring space-time embedded intelligence, where the agent is given, not grown.
5. **Thermodynamics.** Under log loss the floor is the conditional entropy $H(Y\mid M)$. So intelligence, in this sense, is memory that removes entropy about the future, and Landauer's principle charges for it. Mlodinow and Brun showed that the psychological arrow of time matches the thermodynamic one. B3/S23 is irreversible, so time reversal is meaningful only in a reversible CA such as Critters. There, can a grown predictor work only in the direction of coarse-grained entropy increase? And is there a noise threshold above which no seed creates predictive information?

A learning variant asks the grown agent to output a probability of a hidden outcome from experience shown at test time. Its Brier loss should tend to the Bayes risk. Details and the proofs we have: [the strict manuscript](https://github.com/werasaimon/PREPLEXION/blob/main/PREPLEXION_hypothesis_strict.md) and [the ideal-oracle formalization](https://github.com/werasaimon/PREPLEXION/blob/main/PREPLEXION_oracle.md).

## Литература

- Berlekamp E., Conway J., Guy R. *Winning Ways for Your Mathematical Plays*, vol. 2, ch. 25. Academic Press, 1982.
- Chaitin G. Information-theoretic limitations of formal systems. *J. ACM* 21(3):403–424, 1974.
- Conant R., Ashby W. R. Every good regulator of a system must be a model of that system. *Int. J. Systems Sci.* 1(2):89–97, 1970.
- Demski A., Garrabrant S. Embedded agency. [arXiv:1902.09469](https://arxiv.org/abs/1902.09469), 2019.
- Francis B., Wonham W. The internal model principle of control theory. *Automatica* 12(5):457–465, 1976.
- Albert D. *Time and Chance*. Harvard Univ. Press, 2000.
- Anderson P. W. More is different. *Science* 177(4047):393–396, 1972.
- Baez J., Fritz T., Leinster T. A characterization of entropy in terms of information loss. *Entropy* 13(11):1945–1957, 2011; [arXiv:1106.1791](https://arxiv.org/abs/1106.1791).
- Bennett C. H. The thermodynamics of computation — a review. *Int. J. Theor. Phys.* 21(12):905–940, 1982.
- Bérut A. и др. Experimental verification of Landauer's principle… *Nature* 483:187–189, 2012.
- Bialek W., Nemenman I., Tishby N. Predictability, complexity, and learning. *Neural Comput.* 13(11):2409–2463, 2001.
- Crutchfield J., Young K. Inferring statistical complexity. *Phys. Rev. Lett.* 63:105–108, 1989.
- England J. Statistical physics of self-replication. *J. Chem. Phys.* 139:121923, 2013.
- Friston K. The free-energy principle: a unified brain theory? *Nat. Rev. Neurosci.* 11:127–138, 2010.
- Gács P. Reliable cellular automata with self-organization. *J. Stat. Phys.* 103:45–267, 2001; [arXiv:math/0003117](https://arxiv.org/abs/math/0003117).
- Gödel K. Über formal unentscheidbare Sätze… *Monatsh. Math. Phys.* 38:173–198, 1931.
- Hawking S. *A Brief History of Time*, гл. 9. Bantam, 1988.
- Hutter M. The fastest and shortest algorithm for all well-defined problems. *IJFCS* 13(3):431–443, 2002.
- Hutter M. *Universal Artificial Intelligence*. Springer, 2005.
- Landau L. D. К теории фазовых переходов. *ЖЭТФ* 7:19–32, 1937.
- Legg S. Is there an elegant universal theory of prediction? *ALT 2006*, LNCS 4264:274–287; [arXiv:cs/0606070](https://arxiv.org/abs/cs/0606070).
- Landauer R. Irreversibility and heat generation in the computing process. *IBM J. Res. Dev.* 5(3):183–191, 1961.
- Levin L. Universal sequential search problems. *Probl. Inf. Transm.* 9(3):265–266, 1973.
- Lloyd S. Computational capacity of the universe. *Phys. Rev. Lett.* 88:237901, 2002.
- Löb M. Solution of a problem of Leon Henkin. *J. Symb. Logic* 20(2):115–118, 1955.
- Mlodinow L., Brun T. Relation between the psychological and thermodynamic arrows of time. *Phys. Rev. E* 89:052102, 2014.
- Moore E. F. Machine models of self-reproduction. *Proc. Symp. Appl. Math.* 14:17–33, 1962. Myhill J. The converse of Moore's Garden-of-Eden theorem. *Proc. AMS* 14:685–686, 1963.
- von Neumann J. Probabilistic logics and the synthesis of reliable organisms from unreliable components. *Automata Studies*, 43–98, 1956.
- von Neumann J. *Theory of Self-Reproducing Automata*, ed. A. Burks. Univ. Illinois Press, 1966.
- Orseau L., Ring M. Space-time embedded intelligence. *AGI 2012*, LNCS 7716:209–218.
- Rosen R. *Anticipatory Systems: Philosophical, Mathematical and Methodological Foundations*. Pergamon, 1985; 2-е изд. Springer, 2012.
- Rendell P. *Turing Machine Universality of the Game of Life*. Springer, 2016.
- Rice H. G. Classes of recursively enumerable sets and their decision problems. *Trans. AMS* 74(2):358–366, 1953.
- Schrödinger E. *What is Life?* Cambridge Univ. Press, 1944.
- Schmidhuber J. Gödel machines. In *Artificial General Intelligence*, Springer, 2007; [arXiv:cs/0309048](https://arxiv.org/abs/cs/0309048).
- Still S., Sivak D., Bell A., Crooks G. Thermodynamics of prediction. *Phys. Rev. Lett.* 109:120604, 2012.
- Szilard L. Über die Entropieverminderung in einem thermodynamischen System bei Eingriffen intelligenter Wesen. *Z. Phys.* 53:840–856, 1929.
- Solomonoff R. A formal theory of inductive inference, part I. *Inform. Control* 7(1):1–22, 1964.
- Toffoli T., Margolus N. *Cellular Automata Machines*. MIT Press, 1987.
- Toom A. Stable and attractive trajectories in multicomponent systems. *Multicomponent Random Systems*, Adv. Probab. 6:549–575, 1980.
- Turing A. On computable numbers… *Proc. London Math. Soc.* s2-42:230–265, 1936.
- Wissner-Gross A., Freer C. Causal entropic forces. *Phys. Rev. Lett.* 110:168702, 2013.
- Wolpert D. Memory systems, computation, and the second law of thermodynamics. *Int. J. Theor. Phys.* 31(4):743–785, 1992.
- Wolpert D. Physical limits of inference. *Physica D* 237(9):1257–1281, 2008.
- LifeWiki: [Gemini](https://conwaylife.com/wiki/Gemini), [0E0P metacell](https://conwaylife.com/wiki/0E0P_metacell).
