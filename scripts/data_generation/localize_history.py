"""Run from repository root with the path to DataBeli's historical SQL as argument.
Reads literal tuples only. Never executes the source SQL. Python 3.11, standard library.
"""
import ast, random, sys
from decimal import Decimal
from pathlib import Path

rng = random.Random(1729)
first = 'Avery Jordan Rosa Maya Sam Michael Grace Christopher Daniel Olivia Ashley John Jayden Amara Morgan Rachel Sofia Mia Ethan William Wyatt Robert Victoria Harper Leo River Logan Chris Taylor Gabriel Taylor Thomas James Noah Oscar Andrea Nina Mateo Julie Lisa Omar Ana Eric Aria Priya Elijah Owen Aaron Henry Monica'.split()
last = 'Miller Clark Anderson Price Smith Cooper Nguyen Garcia Patel Williams Jones Brown Kim Hall Thompson Hernandez Davis Harris Wilson Lopez Jackson Martinez Ali Campbell Adams Baker Hill Green Lee Chen Nelson Diaz Walker Bell Edwards Flores Murphy Ramos Ortiz Cruz Coleman Singh Barnes Taylor Brooks Moore Campbell Johnson Reed White Carter Hayes Richardson Robinson Lewis Turner Martin Parker King Ward Cook Lewis Collins Grant Foster Allen Scott Wright Young Gomez Collins Watson'.split()
channels = dict(ATM='ATM', UPI='P2P', NEFT='ACH', RTGS='Wire', POS='POS')
rows = {k:[] for k in ('branches','customers','accounts','transactions')}
for line in Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines():
    if line.startswith('INSERT INTO banking.'):
        table = line.split()[2].split('.')[1]
    if line.startswith('('):
        rows[table].append(ast.literal_eval(line.rstrip(',; ')))
assert list(map(len,rows.values())) == [4,4000,4500,15000]
for records in rows.values():
    assert len(set(r[0] for r in records)) == len(records)
for child,index,parent in [('customers',8,'branches'),('accounts',1,'customers'),('accounts',5,'branches'),('transactions',1,'accounts')]:
    assert {r[index] for r in rows[child]} <= {r[0] for r in rows[parent]}
cities = [('Topeka','Northeast'),('Lawrence','Northeast'),('Wichita','South Central'),('Manhattan','North Central')]
rows['branches'] = [(k,city+' Main',city,'KS',region) for (k,*_), (city,region) in zip(rows['branches'],cities)]
rows['customers'] = [(i,rng.choice(first),rng.choice(last),dob,f'AAF-{i:08}',f'customer{i}@example.com',None,kyc,branch)
                     for i,_,_,dob,_,_,_,kyc,branch in rows['customers']]
# Synthetic scale factor for the exercise only. No FX claim.
def usd(value):
    return max(Decimal('0.01'), (Decimal(str(value))/100).quantize(Decimal('0.01')))
rows['accounts'] = [(i,c,'Checking' if kind=='Current' else kind,usd(b),'USD',branch,status,date)
                    for i,c,kind,b,_,branch,status,date in rows['accounts']]
rows['transactions'] = [(i,a,kind,usd(x),stamp,channels[ch],status)
                        for i,a,kind,x,stamp,ch,status in rows['transactions']]
columns = ['branch_code,branch_name,city,state,region','customer_id,first_name,last_name,date_of_birth,token_placeholder,email,phone_number,kyc_status,branch_code','account_id,customer_id,account_type,balance,currency,branch_code,status,opened_date','txn_id,account_id,txn_type,amount,txn_timestamp,channel,status']
def literal(x):
    if x is None: return 'NULL'
    if isinstance(x,str): return "'"+x.replace("'","''")+"'"
    return str(x)
out = Path('sql/source/02_insert_historical_data.sql')
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('w',encoding='utf8',newline='\n') as f:
    f.write("""-- Ad Astra Financial. Adapted from DataBeli 13_Banking_Project historical data.
-- Synthetic USD amounts. Run this entire batch in SSMS against empty source tables.
SET XACT_ABORT ON;
BEGIN TRY
IF DB_NAME() <> 'adastra_db' THROW 50001, 'Select adastra_db first.', 1;
IF EXISTS(SELECT 1 FROM banking.branches) OR EXISTS(SELECT 1 FROM banking.customers)
 OR EXISTS(SELECT 1 FROM banking.accounts) OR EXISTS(SELECT 1 FROM banking.transactions)
 THROW 50002, 'Historical load requires four empty tables. Nothing inserted.', 1;
DECLARE @token sysname = CASE
 WHEN COL_LENGTH('banking.customers','tax_id_token') IS NOT NULL THEN 'tax_id_token'
 WHEN COL_LENGTH('banking.customers','pan_number') IS NOT NULL THEN 'pan_number' END;
IF @token IS NULL THROW 50003, 'Missing customer token column.', 1;
BEGIN TRANSACTION;
""")
    for (table,data),cols in zip(rows.items(),columns):
        for start in range(0,len(data),500):
            values = ',\n'.join('('+','.join(map(literal,r))+')' for r in data[start:start+500])
            sql = f'INSERT INTO banking.{table} ({cols}) VALUES\n{values};'
            if table=='customers':
                sql = 'EXEC(N'+literal(sql).replace('token_placeholder',"' + @token + N'")+');'
            f.write(sql+'\n')
        f.write(f"IF (SELECT COUNT_BIG(*) FROM banking.{table}) <> {len(data)} THROW 50004, 'Unexpected count for {table}.', 1;\n")
    f.write("""COMMIT;
END TRY
BEGIN CATCH
 IF XACT_STATE() <> 0 ROLLBACK;
 THROW;
END CATCH;
""")
