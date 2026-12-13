from transformers import pipeline
from app.embedder import get_embeddings
from sentence_transformers import util
import os
import re

# Force offline mode
os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ['HF_DATASETS_OFFLINE'] = '1'

nli_model = pipeline(
    "text-classification",
    model="cross-encoder/nli-deberta-v3-small"
)


# FALSE POSITIVE FILTER


FALSE_POSITIVE_COMBOS = [
    # Inspection vs Property provision
    (['inspect', 'visit', 'access premises'],
     ['setback', 'parking', 'play area', 'sanctioned plan',
      'land patta', 'building plan', 'municipal']),

    # Document custody vs Property obligations
    (['custody', 'possession of deed', 'original deed',
      'duplicate copy'],
     ['setback', 'parking', 'sanctioned plan',
      'land patta', 'municipal', 'pay rent']),

    # Payment vs Document provisions
    (['shall pay', 'monthly rent', 'pay to the lessor'],
     ['sanctioned plan', 'land patta', 'building plan',
      'municipal', 'setback', 'parking']),

    # Subletting vs Document provisions
    (['sub-let', 'sublet', 'sublease'],
     ['sanctioned plan', 'land patta', 'building plan',
      'municipal', 'setback', 'parking']),

    # Property description vs Obligations
    (['bounded on', 'situated at', 'survey number',
      'sq.ft', 'acres'],
     ['shall pay', 'must pay', 'entitled to',
      'cannot', 'not allowed']),

    # Witness section vs Clauses
    (['witness', 'signed by', 'executed by',
      'in witness whereof'],
     ['shall pay', 'cannot', 'not allowed',
      'must pay']),

    # Schedule/property description vs obligations
    (['schedule of property', 'bounded on the',
      'registration district', 'survey no'],
     ['shall pay', 'must pay', 'not allowed',
      'cannot', 'terminate']),
]

def is_false_positive(clause_a, clause_b):
    text_a = clause_a.lower()
    text_b = clause_b.lower()

    for topic_a_kws, topic_b_kws in FALSE_POSITIVE_COMBOS:
        a_is_topic_a = any(kw in text_a for kw in topic_a_kws)
        b_is_topic_b = any(kw in text_b for kw in topic_b_kws)
        a_is_topic_b = any(kw in text_a for kw in topic_b_kws)
        b_is_topic_a = any(kw in text_b for kw in topic_a_kws)

        if (a_is_topic_a and b_is_topic_b) or \
           (a_is_topic_b and b_is_topic_a):
            return True

    return False


# KEYWORD CONTRADICTION DETECTION


CONTRADICTION_PAIRS = [
    # Permission vs Prohibition
    (['can ', 'may ', 'allowed to', 'permitted to',
      'entitled to', 'has the right to', 'shall have right'],
     ['cannot', 'shall not', 'not allowed', 'prohibited',
      'not permitted', 'has no right', 'shall have no right']),

    # With notice vs Without notice
    (['days notice', 'months notice', 'prior notice',
      'advance notice', 'written notice', 'giving notice'],
     ['without notice', 'without any notice',
      'immediately without', 'forthwith',
      'without prior notice']),

    # With consent vs Without consent
    (['with consent', 'with permission', 'with approval',
      'prior consent', 'written consent',
      'prior written consent'],
     ['without consent', 'without permission',
      'without approval', 'without written consent']),

    # Payment obligation vs Exemption
    (['shall pay', 'must pay', 'liable to pay',
      'required to pay', 'obligated to pay'],
     ['shall not pay', 'not liable', 'exempt from payment',
      'no payment required', 'released from paying']),

    # Subletting allowed vs Prohibited
    (['may sublet', 'can sublet', 'allowed to sublet',
      'sublet with consent', 'right to sublet',
      'sublet the whole'],
     ['shall not sublet', 'cannot sublet',
      'not allowed to sublet', 'no subletting',
      'shall not sub-let']),

    # Refundable vs Non refundable
    (['refundable', 'shall be returned',
      'will be returned', 'to be refunded'],
     ['non-refundable', 'shall not be returned',
      'no refund', 'not refundable']),

    # Advance required vs Not required
    (['advance shall be paid', 'security deposit required',
      'advance payment required', 'deposit required'],
     ['no advance', 'advance shall not be paid',
      'no security deposit', 'without advance',
      'no deposit']),

    # Exclusive use vs Shared
    (['exclusive use', 'sole use', 'only for',
      'exclusively for', 'used only by'],
     ['shared use', 'common use', 'joint use',
      'not exclusively']),

    # Renewable vs Non renewable
    (['shall be renewed', 'can be renewed',
      'option to renew', 'right to renew'],
     ['shall not be renewed', 'cannot be renewed',
      'non-renewable', 'no renewal']),

    # Alteration allowed vs Prohibited
    (['may alter', 'can alter', 'allowed to alter',
      'may make changes', 'can make additions'],
     ['shall not alter', 'cannot alter',
      'no alteration', 'not allowed to alter',
      'without prior consent']),
]

def check_keyword_contradictions(clause_a, clause_b):
    text_a = clause_a.lower()
    text_b = clause_b.lower()

    for positive_kws, negative_kws in CONTRADICTION_PAIRS:
        a_positive = any(kw in text_a for kw in positive_kws)
        a_negative = any(kw in text_a for kw in negative_kws)
        b_positive = any(kw in text_b for kw in positive_kws)
        b_negative = any(kw in text_b for kw in negative_kws)

        if a_positive and b_negative and not a_negative:
            return True, 92.0
        if a_negative and b_positive and not b_negative:
            return True, 92.0

    return False, 0.0


# MAIN DETECTION


def detect_contradictions(clauses):
    conflicts = []
    embeddings = get_embeddings(clauses)
    seen_pairs = set()

    for i in range(len(clauses)):
        for j in range(i + 1, len(clauses)):

            pair_key = (i, j)
            if pair_key in seen_pairs:
                continue

            # Similarity filter
            similarity = util.cos_sim(
                embeddings[i], embeddings[j]
            ).item()

            if similarity < 0.55:
                continue

            # False positive filter
            if is_false_positive(clauses[i], clauses[j]):
                continue

            # Keyword detection first (faster)
            keyword_hit, keyword_conf = \
                check_keyword_contradictions(
                    clauses[i], clauses[j]
                )

            # AI NLI detection
            result = nli_model(
                f"{clauses[i]} [SEP] {clauses[j]}"
            )[0]

            ai_hit = (
                result['label'] == 'contradiction' and
                result['score'] > 0.82
            )
            ai_conf = round(result['score'] * 100, 2)

            # Flag if either method catches it
            if ai_hit or keyword_hit:
                # If both agree — boost confidence
                if ai_hit and keyword_hit:
                    final_conf = min(
                        99.0,
                        max(ai_conf, keyword_conf) + 3.0
                    )
                elif ai_hit:
                    final_conf = ai_conf
                else:
                    final_conf = keyword_conf

                seen_pairs.add(pair_key)
                conflicts.append({
                    'clause_a': f"Clause {i+1}",
                    'clause_b': f"Clause {j+1}",
                    'text_a': clauses[i],
                    'text_b': clauses[j],
                    'confidence': round(final_conf, 2),
                    'explanation': (
                        f"Clause {i+1} and Clause {j+1} "
                        f"appear to contradict each other."
                    ),
                    'fix': ""
                })

    return conflicts