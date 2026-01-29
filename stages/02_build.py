import pandas as pd
from rdkit import Chem
import gzip
import os

def build_brick():
    print("Loading CSV data...")
    df_csv = pd.read_csv("download/tox21_compoundData.csv")
    
    print("Loading SDF data and generating SMILES...")
    sdf_path = "download/tox21.sdf.gz"
    smiles_map = {}
    
    # Using ForwardSDMolSupplier with gzip file object
    with gzip.open(sdf_path, 'rb') as f:
        suppl = Chem.ForwardSDMolSupplier(f)
        for i, mol in enumerate(suppl):
            if mol is not None:
                if mol.HasProp("_Name"):
                    name = mol.GetProp("_Name")
                    try:
                        smi = Chem.MolToSmiles(mol)
                        smiles_map[name] = smi
                    except Exception as e:
                        print(f"Error generating SMILES for {name}: {e}")
                else:
                    # Some SDFs put the name in the first line but RDKit might not put it in _Name if parsed differently
                    # ForwardSDMolSupplier usually puts the title in _Name
                    pass
            if i % 1000 == 0:
                print(f"Processed {i} molecules...", end='\r')
    
    print(f"\nExtracted {len(smiles_map)} SMILES.")
    
    # Map SMILES to DataFrame
    # Try ID first, if not try sdftitle
    df_csv['smiles'] = df_csv['ID'].map(smiles_map)
    
    # Check coverage
    missing = df_csv['smiles'].isna().sum()
    total = len(df_csv)
    print(f"Total records: {total}, Missing SMILES: {missing}")
    
    if missing > 0:
        print("Retrying mapping with 'sdftitle' column...")
        # Fill missing with mapping from sdftitle
        df_csv['smiles'] = df_csv['smiles'].fillna(df_csv['sdftitle'].map(smiles_map))
        missing = df_csv['smiles'].isna().sum()
        print(f"Missing SMILES after retry: {missing}")

    # Save to parquet
    os.makedirs("brick", exist_ok=True)
    output_path = "brick/data.parquet"
    df_csv.to_parquet(output_path)
    print(f"Saved to {output_path}")

if __name__ == "__main__":
    build_brick()
