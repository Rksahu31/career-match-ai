"""Metrics for held-out relevance and skill annotations."""
import math


def precision_at_k(ranked, relevant, k):
    if k < 1: raise ValueError("k must be positive")
    return sum(item in relevant for item in ranked[:k]) / k


def ndcg_at_k(ranked, grades, k):
    if k < 1: raise ValueError("k must be positive")
    def dcg(values): return sum((2**v-1)/math.log2(i+2) for i,v in enumerate(values))
    ideal=dcg(sorted(grades.values(),reverse=True)[:k])
    return dcg([grades.get(item,0) for item in ranked[:k]])/ideal if ideal else 0.0


def pairwise_accuracy(ranked, grades):
    positions={item:i for i,item in enumerate(ranked)}
    pairs=[(a,b) for a in grades for b in grades if grades[a]>grades[b] and a in positions and b in positions]
    return sum(positions[a]<positions[b] for a,b in pairs)/len(pairs) if pairs else 0.0


def extraction_f1(predicted, expected):
    predicted,expected=set(predicted),set(expected)
    p=len(predicted & expected)/len(predicted) if predicted else 0
    r=len(predicted & expected)/len(expected) if expected else 0
    return 2*p*r/(p+r) if p+r else 0.0
