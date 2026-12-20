from pathlib import Path
import json,requests,concurrent.futures as f,zipfile,io,re
base=Path(__file__).parent
refs=json.loads((base/'refs.json').read_text())
files=[
"Statistics_KuaiRec.ipynb loaddata.py kuairec_caption_category.csv README.md",
"scraper.py country_codes.txt output/18.01.11_US_videos.csv README.md",
"03_scripts/00_init_database.sql 03_scripts/01_database_exploration.sql 03_scripts/03_date_range_exploration.sql 03_scripts/07_change_over_time_analysis.sql 03_scripts/08_cumulative_analysis.sql 03_scripts/09_performance_analysis.sql 03_scripts/10_part_to_whole_analysis.sql 03_scripts/11_data_segmentation.sql 03_scripts/12_report_customers.sql 03_scripts/13_report_products.sql 01_datasets/csv-files/gold.fact_sales.csv 01_datasets/csv-files/gold.dim_customers.csv",
"notebooks/ecom_demo.ipynb notebooks/path_patterns.ipynb notebooks/api_showcase.ipynb notebooks/agent_path_analysis.ipynb pyproject.toml src/retentioneering/__init__.py src/retentioneering/datasets/__init__.py",
"examples/user-guide.py examples/power-analysis.py examples/simulated-experiments.py examples/multiple-testing.py examples/custom-metrics.py examples/data-backends.py src/tea_tasting/experiment.py src/tea_tasting/metrics/mean.py pyproject.toml",
"02-Randomised-Experiments.ipynb 09-Non-Compliance-and-LATE.ipynb 13-Difference-in-Differences.ipynb data/app_engagement_push.csv data/online_classroom.csv 08-Instrumental-Variables.ipynb 18-Heterogeneous-Treatment-Effects-and-Personalization.ipynb",
["AdventureWorks Sales Sample/AdventureWorks Sales.pbix","Sample Reports/Sales & Returns Sample v201912.pbix","README.md"],
"03_scripts/init_database.sql 03_scripts/bronze/ddl_bronze.sql 03_scripts/bronze/proc_load_bronze.sql 03_scripts/silver/ddl_silver.sql 03_scripts/silver/proc_load_silver.sql 03_scripts/gold/ddl_gold.sql 04_tests/quality_checks_silver.sql 04_tests/quality_checks_gold.sql 01_datasets/source_crm/sales_details.csv 01_datasets/source_erp/PX_CAT_G1V2.csv",
"R/impact_analysis.R R/impact_model.R R/impact_inference.R R/impact_plot.R R/impact_misc.R vignettes/CausalImpact.Rmd DESCRIPTION NAMESPACE",
"examples/00_quick_start/sar_movielens.ipynb examples/03_evaluate/als_movielens_diversity_metrics.ipynb recommenders/datasets/movielens.py recommenders/datasets/python_splitters.py recommenders/models/sar/sar_singlenode.py recommenders/evaluation/python_evaluation.py pyproject.toml"
]
def get(it):
 n,p=it
 repo,sha=refs[n-1]
 dest=base/'ref'/str(n)/p
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():return
 try:
  r=requests.get('https://raw.githubusercontent.com/'+repo+'/'+sha+'/'+p,timeout=23)
  if r.status_code!=200:print(n,p,r.status_code);return
  data=r.content
  if p.endswith('.ipynb'):
   data='\n'.join(''.join(i.get('source',[])) for i in json.loads(data)['cells']).encode()
  if p.endswith('pbix'):
   z=zipfile.ZipFile(io.BytesIO(data));l=json.loads(z.read('Report/Layout').decode('utf-16-le'))
   data=json.dumps(l,ensure_ascii=False).encode()
   print(n,p,len(r.content),[(i['displayName'],len(i['visualContainers'])) for i in l['sections']])
  dest.write_bytes(data)
 except Exception as ex:print(n,p,str(ex)[:120])
allfiles=[(i,('causal-inference-for-the-brave-and-true/' if i==6 else '')+j) for i,g in enumerate(files,1) for j in (g.split() if isinstance(g,str) else g)]
with f.ThreadPoolExecutor(8) as pool:list(pool.map(get,allfiles))
print(len(allfiles),'checked')
