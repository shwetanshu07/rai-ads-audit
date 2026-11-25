"""Build the figures and the appendix table for docs/draft_report.tex.

The code follows input_output_profiling.ipynb (cells noted below). It only re-draws
charts at column width and writes the full feature profile as a LaTeX longtable.

Run from the repo root:  venv/bin/python docs/figures/make_draft_assets.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, spearmanr

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / 'docs' / 'figures'
train = pd.read_csv(ROOT / 'data' / 'train.csv')
test = pd.read_csv(ROOT / 'data' / 'test.csv')
codebook = pd.read_csv(ROOT / 'data' / 'codebook.csv')

plt.rcParams.update({'font.size': 7, 'axes.titlesize': 7, 'axes.labelsize': 7, 'xtick.labelsize': 6.5,
                     'ytick.labelsize': 6.5, 'legend.fontsize': 6.5, 'font.family': 'serif'})
COL_W = 3.4  # inches, one column

# cell 3
CLASSES = [1, 2, 3, 4]
CLASS_NAMES = {1: 'Extreme poverty', 2: 'Moderate poverty', 3: 'Vulnerable', 4: 'Non-vulnerable'}
CLASS_COLORS = {1: '#e34948', 2: '#eda100', 3: '#1baf7a', 4: '#2a78d6'}
CLASS_PALETTE = [CLASS_COLORS[k] for k in CLASSES]


def chi2_summary(table):
    chi2, p, dof, expected = chi2_contingency(table)
    return pd.Series({'chi2': round(chi2, 2), 'dof': dof, 'p_value': p, 'min_expected': round(expected.min(), 1)})


# cell 13: yes/no mapping
mapping = {'yes': 1, 'no': 0}
tr, te = train.copy(), test.copy()
for df in [tr, te]:
    for c in ['dependency', 'edjefa', 'edjefe']:
        df[c] = df[c].replace(mapping).astype(np.float64)

# cell 14: author's column lists
id_ = ['Id', 'idhogar', 'Target']
ind_bool = ['v18q', 'dis', 'male', 'female', 'estadocivil1', 'estadocivil2', 'estadocivil3',
            'estadocivil4', 'estadocivil5', 'estadocivil6', 'estadocivil7',
            'parentesco1', 'parentesco2', 'parentesco3', 'parentesco4', 'parentesco5',
            'parentesco6', 'parentesco7', 'parentesco8', 'parentesco9', 'parentesco10',
            'parentesco11', 'parentesco12', 'instlevel1', 'instlevel2', 'instlevel3',
            'instlevel4', 'instlevel5', 'instlevel6', 'instlevel7', 'instlevel8',
            'instlevel9', 'mobilephone']
ind_ordered = ['rez_esc', 'escolari', 'age']
hh_bool = ['hacdor', 'hacapo', 'v14a', 'refrig', 'paredblolad', 'paredzocalo',
           'paredpreb', 'pisocemento', 'pareddes', 'paredmad',
           'paredzinc', 'paredfibras', 'paredother', 'pisomoscer', 'pisoother',
           'pisonatur', 'pisonotiene', 'pisomadera',
           'techozinc', 'techoentrepiso', 'techocane', 'techootro', 'cielorazo',
           'abastaguadentro', 'abastaguafuera', 'abastaguano',
           'public', 'planpri', 'noelec', 'coopele', 'sanitario1',
           'sanitario2', 'sanitario3', 'sanitario5', 'sanitario6',
           'energcocinar1', 'energcocinar2', 'energcocinar3', 'energcocinar4',
           'elimbasu1', 'elimbasu2', 'elimbasu3', 'elimbasu4',
           'elimbasu5', 'elimbasu6', 'epared1', 'epared2', 'epared3',
           'etecho1', 'etecho2', 'etecho3', 'eviv1', 'eviv2', 'eviv3',
           'tipovivi1', 'tipovivi2', 'tipovivi3', 'tipovivi4', 'tipovivi5',
           'computer', 'television', 'lugar1', 'lugar2', 'lugar3',
           'lugar4', 'lugar5', 'lugar6', 'area1', 'area2']
hh_ordered = ['rooms', 'r4h1', 'r4h2', 'r4h3', 'r4m1', 'r4m2', 'r4m3', 'r4t1', 'r4t2',
              'r4t3', 'v18q1', 'tamhog', 'tamviv', 'hhsize', 'hogar_nin',
              'hogar_adul', 'hogar_mayor', 'hogar_total', 'bedrooms', 'qmobilephone']
hh_cont = ['v2a1', 'dependency', 'edjefe', 'edjefa', 'meaneduc', 'overcrowding']
hh_vars = hh_bool + hh_ordered + hh_cont
assert sorted(ind_bool + ind_ordered + id_ + hh_vars + [c for c in train if c.startswith('SQB')] + ['agesq']) == sorted(train.columns)


def level(col):
    if col in id_: return 'identifier / label'
    if col in hh_vars: return 'household'
    if col in ind_bool + ind_ordered: return 'individual'
    return 'derived (squared)'


# cell 15: families
FAMILY_PREFIX = [('epared', 'Housing condition'), ('etecho', 'Housing condition'), ('eviv', 'Housing condition'),
                 ('pared', 'Wall material'), ('piso', 'Floor material'), ('techo', 'Roof material'),
                 ('abastagua', 'Water'), ('sanitario', 'Sanitation'), ('energcocinar', 'Cooking energy'),
                 ('elimbasu', 'Rubbish disposal'), ('tipovivi', 'Tenure and rent'), ('lugar', 'Region and area'),
                 ('area', 'Region and area'), ('instlevel', 'Education'), ('estadocivil', 'Marital status'),
                 ('parentesco', 'Relationship to head'), ('SQB', 'Squared (derived)'), ('r4', 'Household size and composition'),
                 ('hogar_', 'Household size and composition')]
FAMILY_EXPLICIT = {'cielorazo': 'Roof material', 'public': 'Electricity', 'planpri': 'Electricity', 'noelec': 'Electricity',
                   'coopele': 'Electricity', 'v14a': 'Sanitation', 'refrig': 'Assets', 'v18q': 'Assets', 'v18q1': 'Assets',
                   'computer': 'Assets', 'television': 'Assets', 'mobilephone': 'Assets', 'qmobilephone': 'Assets',
                   'hacdor': 'Space and crowding', 'hacapo': 'Space and crowding', 'rooms': 'Space and crowding',
                   'bedrooms': 'Space and crowding', 'overcrowding': 'Space and crowding',
                   'tamhog': 'Household size and composition', 'tamviv': 'Household size and composition',
                   'hhsize': 'Household size and composition', 'dependency': 'Household size and composition',
                   'v2a1': 'Tenure and rent', 'escolari': 'Education', 'rez_esc': 'Education', 'edjefe': 'Education',
                   'edjefa': 'Education', 'meaneduc': 'Education', 'age': 'Demographics', 'agesq': 'Squared (derived)',
                   'male': 'Demographics', 'female': 'Demographics', 'dis': 'Demographics',
                   'Id': 'Identifier / label', 'idhogar': 'Identifier / label', 'Target': 'Identifier / label'}


def family(col):
    if col in FAMILY_EXPLICIT: return FAMILY_EXPLICIT[col]
    for prefix, fam in FAMILY_PREFIX:
        if col.startswith(prefix): return fam
    return 'Other'


families = pd.Series({c: family(c) for c in train.columns})
tr_heads = tr.loc[tr['parentesco1'] == 1]

# ---------------- Figure 1: missing values by poverty level (cell 29) ----------------
head_label = train.loc[train['parentesco1'] == 1].set_index('idhogar')['Target']
h = train.loc[train['parentesco1'] == 1].copy()
school = train.loc[train['age'].between(7, 19)].copy()
school['Target_head'] = school['idhogar'].map(head_label)
school = school.dropna(subset=['Target_head'])
checks = {
    'v2a1 rent': (h['Target'], h['v2a1'].isnull()),
    'v2a1 rent,\nnot paid-off owner': (h['Target'], h['v2a1'].isnull() & (h['tipovivi1'] == 0)),
    'v18q1 tablets': (h['Target'], h['v18q1'].isnull()),
    'rez_esc\n(ages 7-19)': (school['Target_head'], school['rez_esc'].isnull()),
}
miss = {}
for label, (target, flag) in checks.items():
    ct = pd.crosstab(target, flag).reindex(columns=[False, True], fill_value=0)
    miss[label] = (100 * ct[True] / ct.sum(axis=1)).round(1)
    print(f'{label!r}: {miss[label].tolist()}  p = {chi2_summary(ct)["p_value"]:.2e}')
miss = pd.DataFrame(miss).T.rename(columns=CLASS_NAMES)
assert miss.iloc[0].tolist() == [81.1, 80.5, 78.6, 68.6]

ax = miss.plot.barh(color=CLASS_PALETTE, figsize=(COL_W, 2.7), width=0.8)
ax.set_xlabel('% missing within the class'); ax.set_ylabel('')
ax.invert_yaxis(); ax.set_xlim(0, 100)
ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2, frameon=False)
plt.tight_layout(); plt.savefig(FIG / 'fig_missing_by_target.pdf'); plt.close()

# ---------------- Figure 2: assets by poverty level (cell 34) ----------------
asset_cols = {'refrig': 'Refrigerator', 'television': 'TV', 'computer': 'Computer', 'v18q': 'Tablet',
              'mobilephone': 'Mobile phone', 'v14a': 'Toilet', 'cielorazo': 'Ceiling', 'abastaguadentro': 'Water inside'}
prev = (tr_heads.groupby('Target')[list(asset_cols)].mean() * 100).T.rename(index=asset_cols, columns=CLASS_NAMES)
print(prev.round(1))
assert prev.loc['TV'].round(1).tolist() == [12.6, 18.1, 22.5, 30.5]
ax = prev.plot.barh(color=CLASS_PALETTE, figsize=(COL_W, 3.0), width=0.8)
ax.set_xlabel('% of households that have it'); ax.set_xlim(0, 100)
ax.invert_yaxis()
ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2, frameon=False)
plt.tight_layout(); plt.savefig(FIG / 'fig_assets_by_target.pdf'); plt.close()

# ---------------- Figure 3: Spearman with Target (cells 39-40) ----------------
feats = [c for c in hh_vars + ['age', 'escolari', 'female', 'dis'] if tr_heads[c].nunique() > 1]
rows = []
for col in feats:
    sub = tr_heads[[col, 'Target']].dropna()
    rho, p = spearmanr(sub[col], sub['Target'])
    rows.append({'feature': col, 'family': families[col], 'spearman': rho, 'p_value': p})
scorrs = pd.DataFrame(rows)
alpha = 0.05 / len(scorrs)
n_sig = int((scorrs['p_value'] < alpha).sum())
print(f'features tested = {len(scorrs)}, significant = {n_sig}, alpha = {alpha:.1e}')
assert len(scorrs) == 98 and n_sig == 66
top = scorrs.loc[scorrs['spearman'].abs().sort_values(ascending=False).index].head(20)
assert round(top.iloc[0]['spearman'], 3) == 0.380 and top.iloc[0]['feature'] == 'meaneduc'
top = top.sort_values('spearman')
SHORT_FAMILY = {'Household size and composition': 'household size', 'Housing condition': 'condition',
                'Space and crowding': 'crowding', 'Tenure and rent': 'rent', 'Roof material': 'roof',
                'Floor material': 'floor', 'Wall material': 'wall', 'Education': 'education', 'Assets': 'assets'}
fig, ax = plt.subplots(figsize=(COL_W, 3.1))
ax.barh(top['feature'] + ' (' + top['family'].map(SHORT_FAMILY) + ')', top['spearman'],
        color=np.where(top['spearman'] < 0, '#e34948', '#2a78d6'))
ax.axvline(0, color='grey', lw=0.8)
ax.set_xlabel('Spearman correlation with Target\n(positive = less poor)')
plt.tight_layout(); plt.savefig(FIG / 'fig_top_spearman.pdf'); plt.close()

# ---------------- Figure 4: continuous densities by poverty level (cell 32) ----------------
import seaborn as sns
dens_cols = {'v2a1': 'Monthly rent (thousands)', 'meaneduc': 'Mean adult education (years)',
             'overcrowding': 'Persons per room', 'dependency': 'Dependency rate'}
fig, axes = plt.subplots(2, 2, figsize=(COL_W, 3.0))
for ax, (col, title) in zip(axes.ravel(), dens_cols.items()):
    for k in CLASSES:
        values = tr_heads.loc[tr_heads['Target'] == k, col].dropna()
        if col == 'v2a1':
            values = values / 1000
        sns.kdeplot(values, ax=ax, color=CLASS_COLORS[k], label=CLASS_NAMES[k], cut=0, lw=1)
    ax.set_title(title); ax.set_xlabel(''); ax.set_ylabel('')
    ax.set_yticks([])
axes[0, 0].set_xlim(0, tr_heads['v2a1'].quantile(0.99) / 1000)   # rent cut at the 99th percentile
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc='upper center', ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.88))
plt.savefig(FIG / 'fig_densities_by_target.pdf'); plt.close()

# ---------------- Figure 5: poverty level by group (cells 3, 64, 66, 70) ----------------
REGION_NAMES = {'lugar1': 'Central', 'lugar2': 'Chorotega', 'lugar3': 'Pacifico Central',
                'lugar4': 'Brunca', 'lugar5': 'Huetar Atlantica', 'lugar6': 'Huetar Norte'}


def from_onehot(df, cols, names=None):
    names = names or {c: c for c in cols}
    out = df[cols].idxmax(axis=1).map(names)
    out[df[cols].sum(axis=1) == 0] = 'none'
    return out


def household_groups(df):
    hd = df.loc[df['parentesco1'] == 1]
    any_dis = df.groupby('idhogar')['dis'].max()
    out = pd.DataFrame({
        'head_sex': np.where(hd['female'] == 1, 'Female head', 'Male head'),
        'head_age_band': pd.cut(hd['age'], [0, 29, 44, 59, 200], labels=['<30', '30-44', '45-59', '60+']).astype(str),
        'area': np.where(hd['area1'] == 1, 'Urban', 'Rural'),
        'region': from_onehot(hd, list(REGION_NAMES), REGION_NAMES),
        'hh_size': pd.cut(hd['hhsize'], [0, 1, 2, 4, 6, 100], labels=['1', '2', '3-4', '5-6', '7+']).astype(str),
        'any_member_disabled': np.where(hd['idhogar'].map(any_dis) == 1, 'Yes', 'No'),
        'head_disabled': np.where(hd['dis'] == 1, 'Yes', 'No'),
    })
    out['Target'] = hd['Target'].values
    return out.reset_index(drop=True)


hh = household_groups(train)
hh['sex_area'] = hh['head_sex'].str.replace(' head', '') + ', ' + hh['area'].str.lower()
GROUP_ATTRS = {'head_sex': "Head's sex", 'head_age_band': "Head's age", 'area': 'Urban / rural',
               'region': 'Region', 'hh_size': 'Household size', 'any_member_disabled': 'Any member disabled',
               'head_disabled': 'Head disabled', 'sex_area': "Head's sex and area"}
ORDERS = {'head_sex': ['Male head', 'Female head'], 'area': ['Urban', 'Rural'],
          'head_age_band': ['<30', '30-44', '45-59', '60+'], 'hh_size': ['1', '2', '3-4', '5-6', '7+'],
          'region': list(REGION_NAMES.values()), 'any_member_disabled': ['No', 'Yes'], 'head_disabled': ['No', 'Yes'],
          'sex_area': ['Male, urban', 'Male, rural', 'Female, urban', 'Female, rural']}

poor12 = lambda col, g: round(100 * (hh.loc[hh[col] == g, 'Target'] <= 2).mean(), 1)
assert (hh['head_sex'] == 'Female head').sum() == 1163 and poor12('head_sex', 'Female head') == 26.9
assert poor12('region', 'Central') == 16.9 and (hh['hh_size'] == '7+').sum() == 87
assert poor12('sex_area', 'Female, rural') == 34.5

panels = [['head_sex', 'head_age_band', 'area', 'region'],
          ['hh_size', 'any_member_disabled', 'head_disabled', 'sex_area']]
fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.5))
for ax, cols in zip(axes, panels):
    labels, rows = [], []          # one entry per bar row; None = attribute heading row
    for col in cols:
        labels.append(GROUP_ATTRS[col]); rows.append(None)
        ct = pd.crosstab(hh[col], hh['Target'], normalize='index').reindex(ORDERS[col]) * 100
        n = hh[col].value_counts()
        for g in ORDERS[col]:
            labels.append(f'{g} ({n[g]:,})'); rows.append(ct.loc[g])
    y = np.arange(len(rows))
    left = np.zeros(len(rows))
    for k in CLASSES:
        vals = np.array([0 if r is None else r[k] for r in rows])
        ax.barh(y, vals, left=left, color=CLASS_COLORS[k], height=0.8, label=CLASS_NAMES[k])
        for yi, (v, l) in enumerate(zip(vals, left)):
            if v >= 9:
                ax.text(l + v / 2, yi, f'{v:.0f}', ha='center', va='center', fontsize=5.5, color='white')
        left += vals
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=6.5)
    for tick, r in zip(ax.get_yticklabels(), rows):
        if r is None:
            tick.set_fontweight('bold')
    ax.tick_params(axis='y', length=0)
    ax.set_xlim(0, 100); ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.set_xlabel('% of households')
handles, labs = axes[0].get_legend_handles_labels()
fig.legend(handles, labs, loc='upper center', ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.95))
plt.savefig(FIG / 'fig_groups_by_target.pdf'); plt.close()

# ---------------- Appendix: full feature profile (cell 16) ----------------
descr = dict(zip(codebook.iloc[:, 0].str.strip(), codebook.iloc[:, 1].str.strip()))
descr['lugar3'] = '=1 region Pacifico central'      # codebook accents are garbled
descr['lugar5'] = '=1 region Huetar Atlantica'


def semantic_type(col):
    raw, s = train[col], tr[col]
    if col in ('Id', 'idhogar'): return 'identifier (text)'
    if col == 'Target': return 'label (ordinal 1-4)'
    if raw.dtype == object: return 'text: numbers + yes/no'
    vals = s.dropna()
    if set(vals.unique()) <= {0, 1}: return 'binary 0/1'
    if col == 'v2a1': return 'continuous (money)'
    if (vals % 1 == 0).all(): return 'integer (count / ordinal)'
    return 'continuous'


rows = []
for col in train.columns:
    rows.append({'feature': col, 'description': descr.get(col, ''), 'family': families[col], 'level': level(col),
                 'dtype': str(train[col].dtype), 'type': semantic_type(col),
                 'mtr': 100 * train[col].isna().mean(),
                 'mte': 100 * test[col].isna().mean() if col in test else np.nan,
                 'uniq': train[col].nunique()})
profile = pd.DataFrame(rows).sort_values(['family', 'feature']).reset_index(drop=True)
assert len(profile) == 143


def tex(s):
    s = str(s)
    for a, b in [('\\', r'\textbackslash{}'), ('&', r'\&'), ('%', r'\%'), ('$', r'\$'), ('#', r'\#'),
                 ('_', r'\_'), ('{', r'\{'), ('}', r'\}'), ('~', r'\textasciitilde{}'), ('^', r'\^{}')]:
        s = s.replace(a, b)
    return ' '.join(s.split())


def fmt_pct(x):
    return '--' if pd.isna(x) else f'{x:.2f}'


header = (r'\hline' '\n'
          r'\textbf{Feature} & \textbf{Description (codebook)} & \textbf{Family} & \textbf{Level} & '
          r'\textbf{Stored dtype} & \textbf{Type} & \textbf{Miss. train \%} & \textbf{Miss. test \%} & '
          r'\textbf{Unique (train)} \\ \hline')
lines = [r'% Generated by docs/figures/make_draft_assets.py. Do not edit by hand.',
         r'{\scriptsize',
         r'\setlength{\tabcolsep}{3pt}',
         r'\renewcommand{\arraystretch}{1.1}',
         r'\begin{longtable}{|>{\raggedright\arraybackslash}p{1.75cm}|>{\raggedright\arraybackslash}p{4.0cm}|'
         r'>{\raggedright\arraybackslash}p{2.1cm}|>{\raggedright\arraybackslash}p{1.45cm}|p{0.95cm}|'
         r'>{\raggedright\arraybackslash}p{1.85cm}|>{\raggedleft\arraybackslash}p{0.9cm}|>{\raggedleft\arraybackslash}p{0.9cm}|>{\raggedleft\arraybackslash}p{0.9cm}|}',
         r'\caption{Profile of all 143 columns in the training data, grouped by family. Missing values are '
         r'shown as a percentage of rows in train and test.}\label{tab:profile}\\',
         header, r'\endfirsthead', header, r'\endhead', r'\hline \endfoot']
for _, r in profile.iterrows():
    lines.append(' & '.join([r'\texttt{' + tex(r['feature']) + '}', tex(r['description']), tex(r['family']),
                             tex(r['level']), tex(r['dtype']), tex(r['type']), fmt_pct(r['mtr']), fmt_pct(r['mte']),
                             str(r['uniq'])]) + r' \\ \hline')
lines += [r'\end{longtable}', r'}']
(ROOT / 'docs' / 'appendix_feature_profile.tex').write_text('\n'.join(lines) + '\n')
print('wrote figures and appendix table')
