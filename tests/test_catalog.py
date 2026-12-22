import unittest
from src.catalog import inventory, BANDS

class CatalogTest(unittest.TestCase):
    def test_inventory(self):
        def feature(id, bounds, cloud, missing=False):
            return {'id':id,'bbox':bounds,'properties':{'eo:cloud_cover':cloud},
                    'assets':{b:{} for b in BANDS if not (missing and b=='scl')}}
        sample={'query':{'bbox':[1,1,2,2]},'features':[
            feature('cloudier',[0,0,3,3],20),
            feature('clear',[0,0,3,3],2),
            feature('partial',[1.5,1.5,3,3],0),
            feature('missing',[0,0,3,3],1,True)]}
        rows=inventory(sample)
        self.assertEqual([x['id'] for x in rows[:2]],['clear','cloudier'])
        self.assertFalse(rows[-1]['eligible_bbox'])
        self.assertFalse(rows[-2]['eligible_bbox'])
        self.assertEqual(next(x for x in rows if x['id']=='missing')['missing_assets'],'scl')
if __name__=='__main__': unittest.main()
