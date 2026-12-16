// Native CSXCAD geometry-only probe; no FDTD operator/solver is launched.
#include "CSPrimLinPoly.h"
#include "CSPropMetal.h"
#include "CSTransform.h"
#include <cstdio>
#include <cmath>
#include <string>
int main(){
 ParameterSet params;CSPropMetal metal(&params);int caseid=0;
 for(int axis=0;axis<3;axis++)for(int neg=0;neg<2;neg++)for(int transformed=0;transformed<2;transformed++) {
  CSPrimLinPoly* q=new CSPrimLinPoly(&params,&metal);q->SetCoordInputType(CARTESIAN,false);q->SetCoordinateSystem(CARTESIAN);q->SetNormDir(axis);q->SetElevation(.1);q->SetLength(neg?-.3:.3);
  double vertices[]={0,0,2,0,2,1,1,1,1,2,0,2};for(double v:vertices)q->AddCoord(v);
  if(transformed){double move[]={.2,-.3,.4};q->GetTransform()->Translate(move);q->GetTransform()->RotateZ(.2);}
  std::string err;bool ok=q->Update(&err);if(!ok)return 2;
  int rejected=0,inside=0,falseExclude=0;unsigned long long hash=1469598103934665603ULL;
  for(int ix=-4;ix<=24;ix++)for(int iy=-4;iy<=24;iy++)for(int iz=-4;iz<=7;iz++){
   double pt[]={ix*.1,iy*.1,iz*.1};double bb[]={pt[0]-.001,pt[0]+.001,pt[1]-.001,pt[1]+.001,pt[2]-.001,pt[2]+.001};bool in=q->IsInside(pt);int candidate=q->IsInsideBox(bb);inside+=in;rejected+=candidate<0;falseExclude+=in&&candidate<0;hash^=in;hash*=1099511628211ULL;
  }
  std::printf("case=%d axis=%d negative=%d transformed=%d inside=%d rejected=%d falseExclude=%d predicateHash=%llu\n",caseid++,axis,neg,transformed,inside,rejected,falseExclude,hash);if(falseExclude)return 3;
 }
 for(int unsupported=0;unsupported<3;unsupported++){
  auto* q=new CSPrimLinPoly(&params,&metal);q->SetCoordInputType(unsupported==2?CYLINDRICAL:CARTESIAN,false);q->SetNormDir(2);q->SetElevation(.1);q->SetLength(unsupported==0?0:.2);double vertices[]={0,0,1,0,0,1};int n=unsupported==1?4:6;for(int i=0;i<n;i++)q->AddCoord(vertices[i]);std::string err;q->Update(&err);double bb[]={10,11,10,11,10,11};std::printf("unsupported=%d candidate=%d\n",unsupported,q->IsInsideBox(bb));
 }
 return 0;
}
