#!/usr/bin/env python3
"""Verify the finite QRACM subset-sum exponent using exact probabilities.

Run with Python 3 and mpmath 1.3.0. All parameters are embedded below.
Only arithmetic feasibility is checked. The list-distribution, survival,
occurrence and coherent-access assumptions are those stated in the paper.
No optimizer, external data, network access or output files are used.
"""

from fractions import Fraction
from mpmath import iv


ALPHABET = (-1, 0, 1, 2)
DEPTH = 4
SCALE = 10**14
TARGET = Fraction(209420547, 1000000000)
BOTTOM_HEIGHT = Fraction(5235513524999, 25000000000000)
SOURCE_FRACTION = Fraction(1, 3)
PRECISION = 100

# For each coordinate class, the root row contains five nonfinal split
# numerators. Subsequent rows, at nodes 1 through 14, contain eight each.
# Split groups are ordered by their sum, then by the left digit. The final
# probability in each group is one minus the sum of the listed values.
ROOT_SPLITS = [[2059290749086, 94392514021394, 57761982929, 28001193428001, 71376057353954], [8311792964634, 88434168363132, 647647124275, 59146267735902, 39822113745598]]

INTERNAL_SPLITS = [[[41170454001357, 767541796186, 96895266897401, 2961983585, 28983646690146, 69096553573269, 11223342864, 98173667026832], [50011688461373, 652309936976, 98710570360682, 4061639630, 50736666287741, 49249061558604, 1089086894291, 98066424219013], [49513494081394, 332813535596, 99050156287301, 4661223879, 31478639508920, 68505252741331, 113451570226, 94361437622233], [52273166275604, 2997487959154, 95910053928300, 24898849492, 50673142305138, 49296186502090, 8868578485545, 86304257842412], [49802429205679, 522966878686, 98933885251482, 6902360246, 50292657288488, 49682228094145, 1037367132498, 96347797862599], [49666799958868, 541008937017, 98793257028918, 11114248950, 50023569360174, 49921691896216, 706643204692, 95336408132397], [5881853462091, 211436232, 99764245833896, 0, 1384417759290, 98615582240710, 0, 100000000000000], [72226396058289, 77035520554, 99913360540944, 0, 76156953897747, 23843046102253, 0, 100000000000000], [50002051025741, 496826508193, 99006439675603, 0, 50001588054513, 49998411945487, 1969714, 99999998030286], [50018855343826, 390294423816, 99220856349542, 174, 49956405897675, 50043594102151, 0, 99999998732681], [49994578178828, 119589458980, 99760796694370, 968194, 49998491820939, 50001507210867, 0, 99999557327889], [50001065104427, 115532586458, 99768938168000, 0, 49999893741526, 50000104506602, 36344798, 99995214532110], [50003701348177, 129083772697, 99741853625080, 14213658, 50001139945924, 49998839037804, 17648191694, 99977134302819], [50000507239121, 130594158566, 99738814518289, 5408938, 50000111490473, 49999883100589, 14007849086, 99984034244400]], [[56321087239664, 1474451701769, 96840990629370, 6862303632, 40069786509541, 58850704103115, 709761974263, 92745061840171], [50471747706823, 4333492670162, 90743699574583, 331667831500, 48557521351877, 50581233566268, 4840126523019, 90834797664102], [60437845469755, 527520954664, 98924045080827, 414886188, 38601461314022, 61321852352080, 94070985205, 73401448205160], [52663315099929, 3509954016122, 95410073285811, 32305018718, 50835826787310, 49124528189654, 8705818391967, 86185395591768], [49369006811999, 3074493438913, 91322154809732, 147799052536, 47328057182409, 51750193710163, 6859437969846, 83015498683715], [49106823465944, 3190384996186, 91567541853341, 168966387662, 47687995577701, 51490978680966, 6388341202959, 82089658572741], [55853235637012, 153785424874, 99812995999068, 0, 78331643678195, 21668356321805, 0, 100000000000000], [56488110241965, 21666453444, 99916895088435, 0, 21297234839212, 78702765160788, 0, 100000000000000], [50001470575275, 515471188334, 98969094173780, 0, 50001190308093, 49998808527941, 0, 100000000000000], [50018909295198, 668832744586, 98665057392308, 0, 49955915107814, 50044084892186, 0, 99999960814186], [49998951016444, 1124736157198, 97750490831431, 8024873091, 49991255379381, 49992690782922, 1312650387152, 97373849083877], [50000119813251, 1191874713561, 97616271196243, 1229400719, 49999149799215, 49998389336421, 150059498120, 99699399714566], [49999854978481, 1130881632755, 97738230634304, 7673857250, 49992358061406, 49992293847540, 1294649986547, 97410619647943], [49999766288262, 1177449392468, 97645089093448, 1867593972, 49998065778384, 49998185669334, 290559581868, 99415163019941]]]

# Filter rows use lexicographic ordered pairs with sum in ALPHABET.
# At nodes 1 through 6, each row gives the first two label numerators.
# Label 2 has the complementary probability. Other filters are constant.
FILTER_NUMERATORS = [[[[950240543695, 85], [12279483400097, 0], [99140748194363, 53501], [64026025, 11250288], [2194625762, 35294], [32195577394, 17], [53360735886617, 28935663], [85012, 208734643443], [2792980, 693124200], [44640951, 399051], [3102, 99769171294672], [69148683, 43857930616905]], [[264615, 48364363949185], [401, 48366310343986], [0, 50707205908677], [14709361654, 48345610960814], [51864717, 48360785299421], [74463, 48362943349750], [49687344, 50790146484817], [1024402199979, 47856318925312], [3761836272, 48357816370110], [16575377, 48419501027631], [78591570661566, 8722862514458], [16738814111899, 27182905432435]], [[53234158013447, 141567047309], [44070199901835, 17328739744265], [4230580903588, 92449975736031], [53318834645816, 2769923], [53312057469379, 1102442375], [53226870263907, 158367077046], [49336965102967, 10167167050648], [53319654710571, 31794], [53313385144755, 12702518], [53310785820587, 1902606384], [53585088311781, 44179], [53413289235013, 11034]], [[1517073166879, 51127874532528], [63789806217046, 18835919997992], [24069463694483, 35080888834755], [4425027244, 51433348137489], [39973404263, 51737659942584], [4344629128068, 49615646172613], [22785199508186, 35554824157693], [71250138, 51281335619834], [734739090, 51643543209774], [1747342226583, 52732838089063], [3146188598553, 47164209474068], [72455930150, 4140859819985]], [[900599, 44337553127721], [19927, 44344772813550], [1482567230, 84162857538052], [155577417622, 44240640685300], [74578844, 44311140719788], [1637530, 44320630466050], [0, 86977766159450], [5853731246022, 41715435560163], [2919114452, 44308906944978], [1121173627, 44237580452686], [53644969402182, 20226663983181], [84247498258, 43324827836859]], [[43191615630530, 56808379004381], [43198312959386, 56801686975853], [51343761696252, 48654386765844], [42594909772293, 56080071357130], [43179243425166, 56820116860764], [43186031909970, 56813960065505], [58283381664657, 41633316039298], [30247830555878, 39828630676480], [43169092870034, 56811600952623], [43190296470828, 56806928075176], [5272973289966, 7139669697319], [43315089777866, 56309237841574]]], [[[48511778460975, 15], [48512000209318, 0], [48524077107304, 0], [48510529013920, 181467288], [48511195916890, 1540923], [48511396052893, 3205], [48526700779094, 4012043], [48355320679744, 319526568615], [48509629764396, 2610673096], [48511384249581, 5288551], [1534309416556, 96827091067702], [41176419597797, 14784259243554]], [[7844213008, 91751146562644], [6796774, 38228580000512], [714125, 744170491896], [8453962144696, 91523412569532], [187979053967, 99146073508647], [351215893, 89231250076745], [839424150, 13001755640505], [65336729337657, 34663048045108], [3732061598725, 96251415285935], [7611762210, 99707252302615], [98952967718903, 1047032042976], [67503842610134, 32496013346399]], [[51068875734577, 20756843285305], [51068441994517, 20757244686871], [33362506262721, 36640622125714], [51071945059201, 20754084011678], [51070585480270, 20755292297630], [51070071423824, 20755761716499], [39436132833248, 30670966284533], [51072522455296, 20753580417283], [51071081369058, 20754857324930], [51070854352364, 20755083188793], [51085481506275, 20741538629196], [51080066393381, 20746641694520]], [[1750056298328, 50727490172724], [69674642769213, 15681362034211], [22509320637132, 31248610966326], [4624552711, 51318066698376], [43867706938, 51518946913020], [5374781746307, 48850003255060], [23404110023541, 30724999967344], [95205368, 51192260980926], [938550415, 51451366719370], [946844795340, 53038212581793], [4045608418632, 46789572191345], [82590302827, 4014076943259]], [[5843432182, 53586148456651], [105105686, 53587249964518], [99736850, 53797822439545], [11056009923596, 47669478534833], [113214808191, 53529084568466], [2044458178, 53586682272130], [214597403, 53912195250511], [58733207612627, 22117344378548], [1282519047574, 52903445431002], [25057818782, 53570397666347], [88517320638018, 6170252097485], [6959849413987, 50108874312932]], [[45047361679547, 54946790301146], [45094435095963, 54905430912817], [47522483222785, 52477320328978], [39937621979346, 48847743731711], [44951890313167, 54937193102982], [45045342885999, 54952104364705], [48272647614759, 51726352777082], [19842689924931, 24280517200818], [44493034045345, 54401064101708], [44993906673234, 54962160982898], [7400889150775, 9018408217436], [42365037791625, 51943415036535]]]]

# K[v] is the cumulative modulus shared by the two children of v.
CHILD_MODULI = {1: Fraction(12381267142031, 25000000000000), 2: Fraction(13936976987643, 25000000000000), 3: Fraction(5753903467923, 20000000000000), 4: Fraction(39117976050133, 100000000000000), 5: Fraction(41212594208621, 100000000000000), 6: Fraction(10298840070781, 25000000000000), 7: Fraction(7827463240981, 100000000000000), 8: Fraction(247268468429, 3125000000000), 9: Fraction(754308082497, 4000000000000), 10: Fraction(8597440735169, 50000000000000), 11: Fraction(5230643358339, 25000000000000), 12: Fraction(4188410819719, 20000000000000), 13: Fraction(20923605695499, 100000000000000), 14: Fraction(20942054100903, 100000000000000)}


def require(condition, message):
    """Raise an explicit error even if Python assertions are disabled."""
    if not condition:
        raise ArithmeticError(message)


def normalized(values, message):
    require(all(p >= 0 for p in values), message + ": negative probability")
    require(sum(values) == 1, message + ": probabilities do not sum to one")


def marginal(law, positions):
    result = {}
    for symbols, probability in law.items():
        key = tuple(symbols[position] for position in positions)
        result[key] = result.get(key, Fraction(0)) + probability
    return result


def reconstruct_probabilities():
    """Reconstruct every exact joint law, marginal and filter extension.

    The two physical coordinate classes have weight one half. Root sums
    0 and 1 each have probability one half. All other parent types follow
    from the displayed conditional splits and their exact child marginals.
    """
    require(len(ROOT_SPLITS) == len(INTERNAL_SPLITS) == len(FILTER_NUMERATORS) == 2,
            "Expected two coordinate classes")
    internal_count = 2**DEPTH - 1
    node_count = 2**(DEPTH + 1) - 1
    pair_order = tuple((x, y) for x in ALPHABET for y in ALPHABET
                       if x + y in ALPHABET)
    all_joints, all_types, all_filters = [], [], []
    for coordinate_class in range(2):
        require(len(ROOT_SPLITS[coordinate_class]) == 5, "Root split dimension")
        require(len(INTERNAL_SPLITS[coordinate_class]) == 14,
                "Internal split dimension")
        require(len(FILTER_NUMERATORS[coordinate_class]) == 6,
                "Filter dimension")
        types = [{0: Fraction(1, 2), 1: Fraction(1, 2)}] + [None] * (node_count - 1)
        joints, filters = [], []
        for node in range(internal_count):
            row = (ROOT_SPLITS[coordinate_class] if node == 0
                   else INTERNAL_SPLITS[coordinate_class][node - 1])
            require(len(row) == (5 if node == 0 else 8), "Split row dimension")
            require(all(isinstance(x, int) and 0 <= x <= SCALE for x in row),
                    "Invalid split numerator")
            cursor, joint = 0, {}
            parent_sums = (0, 1) if node == 0 else ALPHABET
            for parent_sum in parent_sums:
                pairs = [(x, parent_sum - x) for x in ALPHABET
                         if parent_sum - x in ALPHABET]
                count = len(pairs) - 1
                probabilities = [Fraction(x, SCALE) for x in row[cursor:cursor + count]]
                cursor += count
                probabilities.append(1 - sum(probabilities))
                normalized(probabilities, "Conditional split")
                for pair, probability in zip(pairs, probabilities):
                    joint[pair] = types[node].get(parent_sum, Fraction(0)) * probability
            require(cursor == len(row), "Unused split parameters")
            normalized(list(joint.values()), "Joint type")
            sum_type = {}
            for (x, y), probability in joint.items():
                sum_type[x + y] = sum_type.get(x + y, Fraction(0)) + probability
            require(sum_type == types[node], "Parent sum type mismatch")
            left_type = {x: sum(p for (a, b), p in joint.items() if a == x)
                         for x in ALPHABET}
            right_type = {y: sum(p for (a, b), p in joint.items() if b == y)
                          for y in ALPHABET}
            types[2 * node + 1], types[2 * node + 2] = left_type, right_type
            normalized(list(left_type.values()), "Left marginal")
            normalized(list(right_type.values()), "Right marginal")
            channel = {}
            if 1 <= node <= 6:
                filter_rows = FILTER_NUMERATORS[coordinate_class][node - 1]
                require(len(filter_rows) == len(pair_order), "Filter row count")
                require(set(joint) == set(pair_order), "Filter support mismatch")
                for pair, numerators in zip(pair_order, filter_rows):
                    require(len(numerators) == 2 and all(isinstance(x, int) for x in numerators),
                            "Filter row dimension")
                    first = tuple(Fraction(x, SCALE) for x in numerators)
                    channel[pair] = first + (1 - sum(first),)
            else:
                channel = {pair: (Fraction(1), Fraction(0), Fraction(0))
                           for pair in joint}
            extended = {}
            for pair, probabilities in channel.items():
                normalized(probabilities, "Filter channel")
                for label, probability in enumerate(probabilities):
                    extended[pair + (label,)] = joint[pair] * probability
            require(marginal(extended, (0, 1)) == joint, "Filter extension mismatch")
            joints.append(joint)
            filters.append(extended)
        all_joints.append(joints)
        all_types.append(types)
        all_filters.append(filters)
    return all_joints, all_types, all_filters


def interval(value):
    value = Fraction(value)
    return iv.mpf(value.numerator) / value.denominator


def entropy(values):
    """Directed interval enclosure of the entropy of an exact rational law."""
    return -sum((interval(p) * iv.log(interval(p), 2) for p in values if p), interval(0))


def interval_max(values):
    values = list(values)
    return iv.mpf([max(value.a for value in values), max(value.b for value in values)])


def information_features(joints, types, filters):
    """Average the classwise information quantities before any cost maximum."""
    node_count, internal_count = len(types[0]), len(joints[0])
    h = [interval(0) for _ in range(node_count)]
    f = [interval(0) for _ in range(internal_count)]
    features = [(interval(0),) * 3 for _ in range(internal_count)]
    for coordinate_class in range(2):
        for node, distribution in enumerate(types[coordinate_class]):
            h[node] += entropy(distribution.values()) / 2
        for node, joint in enumerate(joints[coordinate_class]):
            left, right = types[coordinate_class][2 * node + 1:2 * node + 3]
            joint_entropy = entropy(joint.values())
            f[node] += (joint_entropy - entropy(left.values()) - entropy(right.values())) / 2
            if node == 0 or node >= 7:
                # The channel is constant; its three information values are exactly zero.
                require(all(p == 0 for (x, y, z), p in filters[coordinate_class][node].items() if z != 0),
                        "Constant filter expected")
                continue
            extended = filters[coordinate_class][node]
            center_entropy = entropy(marginal(extended, (2,)).values())
            alpha = entropy(left.values()) + center_entropy - entropy(marginal(extended, (0, 2)).values())
            beta = entropy(right.values()) + center_entropy - entropy(marginal(extended, (1, 2)).values())
            kappa = joint_entropy + center_entropy - entropy(extended.values())
            features[node] = tuple(old + new / 2 for old, new in zip(features[node], (alpha, beta, kappa)))
    return h, f, features


# Affine expressions have exact rational coefficients in the entropy features.
# They establish the root and full-source identities before interval evaluation.
def affine_sum(*expressions):
    result = {}
    for expression in expressions:
        for key, coefficient in expression.items():
            result[key] = result.get(key, Fraction(0)) + coefficient
    return {key: coefficient for key, coefficient in result.items() if coefficient}


def affine_scale(multiplier, expression):
    return {key: Fraction(multiplier) * coefficient for key, coefficient in expression.items()
            if multiplier * coefficient}


def constant(value):
    return {"one": Fraction(value)} if value else {}


def evaluate(expression, features):
    return sum((interval(coefficient) * features[key] for key, coefficient in expression.items()), interval(0))


def reconstruct_rates(h, f):
    """Construct every list/modulus rate, preserving exact symbolic identities."""
    require(set(CHILD_MODULI) == set(range(1, 15)), "Modulus table dimension")
    require(0 < SOURCE_FRACTION < 1 and SOURCE_FRACTION == Fraction(1, 3),
            "Full-source split must be one third")
    require(BOTTOM_HEIGHT == Fraction(5235513524999, 25000000000000),
            "Common stored bottom height mismatch")
    feature_values = {"one": interval(1), "h15": h[15]}
    feature_values.update({"f" + str(node): value for node, value in enumerate(f)})
    child = {node: constant(value) for node, value in CHILD_MODULI.items()}
    lists = {node: constant(BOTTOM_HEIGHT) for node in range(16, 31)}
    lists[15] = affine_sum({"h15": Fraction(1)}, affine_scale(-1, child[7]))
    child[0] = affine_sum(*lists.values(), constant(-1),
                          *[affine_scale(-1, child[node]) for node in range(1, 7)],
                          *[child[node] for node in range(7, 15)],
                          *[{"f" + str(node): Fraction(1)} for node in range(15)])
    moduli = {0: constant(1)}
    moduli.update({node: child[(node - 1) // 2] for node in range(1, 31)})
    for node in reversed(range(15)):
        lists[node] = affine_sum(lists[2 * node + 1], lists[2 * node + 2],
                                 affine_scale(-1, moduli[node]), child[node],
                                 {"f" + str(node): Fraction(1)})
    require(lists[0] == {}, "Root list recurrence is not identically zero")
    require(affine_sum({"h15": Fraction(1)}, affine_scale(-1, moduli[15]),
                       affine_scale(-1, lists[15])) == {},
            "Implicit bottom is not the complete modular type domain")
    require(all(lists[node] == constant(BOTTOM_HEIGHT) for node in range(16, 31)),
            "Stored bottom heights differ")
    return ({node: evaluate(value, feature_values) for node, value in lists.items()},
            {node: evaluate(value, feature_values) for node, value in moduli.items()},
            {node: evaluate(value, feature_values) for node, value in child.items()})


def decimal_bound(value, places=15, upper=True):
    """Format an endpoint with decimal rounding away from the interval."""
    sign, mantissa, exponent, _ = value._mpi_[1 if upper else 0]
    endpoint = Fraction((-1 if sign else 1) * mantissa) * Fraction(2) ** exponent
    scaled = endpoint * 10**places
    integer = (-((-scaled.numerator) // scaled.denominator) if upper
               else scaled.numerator // scaled.denominator)
    prefix = "-" if integer < 0 else ""
    integer = abs(integer)
    return prefix + str(integer // 10**places) + "." + str(integer % 10**places).zfill(places)


def verify():
    """Check all finite constraints and complete resource bounds in the paper."""
    iv.dps = PRECISION
    require(DEPTH == 4 and ALPHABET == (-1, 0, 1, 2), "Architecture mismatch")
    require(TARGET == Fraction(209420547, 1000000000), "Target mismatch")
    joints, types, filters = reconstruct_probabilities()
    h, f, filter_features = information_features(joints, types, filters)
    lists, moduli, child_moduli = reconstruct_rates(h, f)
    implicit = (0, 1, 3, 7, 15)
    stored = [node for node in range(1, 31) if node not in implicit]
    bottom_stored = [node for node in stored if node >= 15]
    internal_stored = [node for node in stored if node < 15]
    require(len(bottom_stored) == 15 and len(internal_stored) == 11,
            "Stored source or internal merge missing")
    target = interval(TARGET)
    positive_checks = {}

    def positive(name, value):
        require(value.a > 0, name + ": lower interval endpoint is not positive")
        positive_checks[name] = value

    # Structural zero rates are established symbolically in reconstruct_rates.
    for node in range(1, 31):
        positive("list rate " + str(node), lists[node])
        positive("modulus rate " + str(node), moduli[node])
        positive("modulus upper bound " + str(node), 1 - moduli[node])
        if node != 15:
            positive("type capacity " + str(node), h[node] - moduli[node] - lists[node])
    for node in range(15):
        positive("nested modulus " + str(node), moduli[node] - child_moduli[node])
        positive("useful pair information " + str(node), -f[node])
    for node in range(1, 7):
        alpha, beta, kappa = filter_features[node]
        positive("query information " + str(node), alpha)
        positive("data information " + str(node), beta)
        positive("query incidence " + str(node), kappa - alpha)
        positive("data incidence " + str(node), kappa - beta)
        positive("filtered pair information " + str(node), -f[node] + kappa - alpha - beta)

    # Full right-source storage and every one of the fifteen stored sources.
    source = interval(SOURCE_FRACTION) * h[15]
    positive("right source domain", source)
    positive("complementary source domain", (1 - interval(SOURCE_FRACTION)) * h[15])
    static_costs = {"implicit right-source construction": source}
    for node in stored:
        static_costs["raw list " + str(node)] = lists[node]
    for node in bottom_stored:
        support = (lists[node] + moduli[node]) / 2
        positive("source half-domain " + str(node), h[node] / 2 - support)
        static_costs["stored source " + str(node)] = support

    # Stored merges report every output; both candidate visits and empty
    # query-address headers are counted. All index writes are charged fully.
    for node in internal_stored:
        left, right = lists[2 * node + 1], lists[2 * node + 2]
        alpha, beta, kappa = filter_features[node]
        delta = moduli[node] - child_moduli[node]
        query_tree = left + kappa - alpha
        candidate_tree = left + right - delta + kappa - alpha - beta
        report = (interval_max((query_tree, candidate_tree)) + lists[node]) / 2
        static_costs["stored merge " + str(node)] = interval_max((
            left, right, lists[node], kappa, right + kappa - beta, report))
    for node in implicit[:-1]:
        alpha, beta, kappa = filter_features[node]
        static_costs["implicit family " + str(node)] = kappa
        static_costs["implicit right index " + str(node)] = lists[2 * node + 2] + kappa - beta

    # Bottom-to-root nested amplitude amplification, using the actual
    # occurrence preparation recurrence rather than a free penalty budget.
    generator = interval_max((interval(0), moduli[15] - source)) / 2
    for node in reversed(implicit[:-1]):
        alpha, beta, kappa = filter_features[node]
        delta = moduli[node] - child_moduli[node]
        right = lists[2 * node + 2]
        address_penalty = kappa - alpha - right + delta - f[node]
        candidate_penalty = kappa - alpha - beta - f[node]
        positive("implicit pair information " + str(node), candidate_penalty)
        generator += interval_max((address_penalty, candidate_penalty)) / 2
    static = interval_max(static_costs.values())
    time = interval_max((static, generator))
    for name, cost in static_costs.items():
        positive("target gap: " + name, target - cost)
    positive("target gap: implicit preparation", target - generator)
    positive("target gap: total time", target - time)
    positive("target gap: total space", target - static)
    return {
        "time": time,
        "space": static,
        "implicit_preparation": generator,
        "target_margin": target - time,
        "minimum_positive_margin": interval_max((-value for value in positive_checks.values())) * -1,
        "checked_inequalities": len(positive_checks),
    }


def main():
    result = verify()
    print("PASS: QRACM exact probability laws and all finite resource inequalities")
    print("Interval precision:", PRECISION, "decimal digits")
    print("Time exponent upper bound:", decimal_bound(result["time"]))
    print("Total-space exponent upper bound:", decimal_bound(result["space"]))
    print("Implicit preparation upper bound:", decimal_bound(result["implicit_preparation"]))
    print("Target exponent: 0.209420547")
    print("Target margin lower bound:", decimal_bound(result["target_margin"], 18, upper=False))
    print("Minimum positive margin lower bound:",
          decimal_bound(result["minimum_positive_margin"], 18, upper=False))
    print("Checked strict inequalities:", result["checked_inequalities"])
    print("Algorithmic assumptions remain conditional, as stated in the paper.")


if __name__ == "__main__":
    main()
