import pathlib,sys,json
BASE=pathlib.Path(__file__).parent;sys.path.insert(0,str(BASE/'adapted'))
import field2d,channel,engine,fdsolve
field2d.STACK={
 'top':dict(t=.035,below=[(.0994,4.1)],above=None),'bottom':dict(t=.035,below=[(.0994,4.1)],above=None),
 'inner1':dict(t=.0152,below=[(.25,4.23)],above=[(.0994,4.1)]),'inner2':dict(t=.0152,below=[(.2028,4.4)],above=[(.25,4.23)]),
 'inner3':dict(t=.0152,below=[(.25,4.23)],above=[(.2028,4.4)]),'inner4':dict(t=.0152,below=[(.0994,4.1)],above=[(.25,4.23)])}
# Ideal planes on either side are an explicit reference approximation, not actual plane-gap/coplanar proof.
channel.LAYERS=dict(zip(['top','inner1','inner2','inner3','inner4','bottom'],[0,.1245,.3897,.6077,.8729,.9974]))
field2d.TAN_D=.02;field2d.ROUGH_RMS=1e-6
engine.SOLVER='fd'
