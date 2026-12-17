#!/usr/bin/env python3
import csv
import math
import os
import time

MAPS = [[], [(3.5,3.8,.65),(6,4.6,.7),(8.6,3.6,.6)],
        [(4,5.15,.65),(4,2.85,.65),(6,5.2,.65),(6,2.9,.65),(8,5.1,.65),(8,2.8,.65)]]

def clearance(x,y,scene):
    return min([x,12-x,y,8-y]+[math.hypot(x-u,y-v)-r for u,v,r in MAPS[scene]])-.25

def grid(scene):
    return [100 if clearance((i+.5)*.05,(j+.5)*.05,scene)<=-.22 else 0
            for j in range(160) for i in range(240)]

def advance(x,y,h,v,w,dt):
    a=w*dt/2
    s=2*v*math.sin(a)/w if w else v*dt
    return x+s*math.cos(h+a),y+s*math.sin(h+a),h+2*a

def main():
    import rospy as ros
    import tf2_ros
    import actionlib
    from geometry_msgs.msg import Twist, TransformStamped, PoseStamped
    from nav_msgs.msg import OccupancyGrid, Odometry, Path
    from visualization_msgs.msg import Marker
    from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
    ros.init_node('lab')
    scene=ros.get_param('~scene')
    assert scene in (0,1,2)
    auto=ros.get_param('~auto')
    weight=ros.get_param('~weight')
    pub=ros.Publisher('/map',OccupancyGrid,queue_size=1,latch=True)
    odom=ros.Publisher('/odom',Odometry,queue_size=1)
    trail=ros.Publisher('/driven',Path,queue_size=1)
    body=ros.Publisher('/vehicle',Marker,queue_size=1)
    tf=tf2_ros.TransformBroadcaster()
    m=OccupancyGrid()
    m.header.frame_id='map'
    m.header.stamp=ros.Time.now()
    m.info.map_load_time=m.header.stamp
    m.info.resolution=.05
    m.info.width,m.info.height=240,160
    m.info.origin.orientation.w=1
    m.data=grid(scene)
    pub.publish(m)
    client=actionlib.SimpleActionClient('/move_base',MoveBaseAction)
    cmd=(0,0,0)
    def update(msg):
        nonlocal cmd
        cmd=(time.monotonic(),msg.linear.x,msg.angular.z)
    sub=ros.Subscriber('/cmd_vel',Twist,update,queue_size=1)
    path=Path()
    path.header.frame_id='map'
    x,y,h,length=1.,4.,0.,0.
    closest=clearance(x,y,scene)
    rate=ros.Rate(30)
    previous=time.monotonic()
    started=None
    done=False
    directory=os.environ.get('DWA_RESULTS_DIR',os.path.expanduser('~/dwa_results'))
    os.makedirs(directory,exist_ok=True)
    filename=os.path.join(directory,'scene%d_k%g_%d.csv'%(scene,weight,time.time_ns()))
    ros.loginfo('CSV: '+filename)
    with open(filename,'w',buffering=1,newline='') as file:
        writer=csv.writer(file)
        writer.writerow('time_s x y yaw v w length gap min_gap status'.split())
        count=0
        while not ros.is_shutdown():
            now=time.monotonic()
            stamp=ros.Time.now()
            dt=min(.1,now-previous)
            previous=now
            received,v,w=cmd
            if now-received>.4 or done:
                v=w=0.
            x,y,h=advance(x,y,h,v,w,dt)
            length+=abs(v)*dt
            gap=clearance(x,y,scene)
            closest=min(gap,closest)
            o=Odometry()
            o.header.frame_id='odom'
            o.header.stamp=stamp
            o.child_frame_id='base_link'
            p=o.pose.pose
            p.position.x,p.position.y=x,y
            p.orientation.z,p.orientation.w=math.sin(h/2),math.cos(h/2)
            o.twist.twist.linear.x=v
            o.twist.twist.angular.z=w
            tr=TransformStamped()
            tr.header=o.header
            tr.child_frame_id='base_link'
            tr.transform.translation.x,tr.transform.translation.y=x,y
            tr.transform.rotation=p.orientation
            tf.sendTransform(tr)
            odom.publish(o)
            count+=1
            if count%5==0:
                path.header.stamp=stamp
                pose=PoseStamped()
                pose.header.frame_id='map'
                pose.header.stamp=stamp
                pose.pose=p
                if not path.poses or math.hypot(x-path.poses[-1].pose.position.x,y-path.poses[-1].pose.position.y)>.015:
                    path.poses.append(pose)
                trail.publish(path)
                marker=Marker()
                marker.header=path.header
                marker.type=Marker.CYLINDER
                marker.pose=p
                marker.scale.x=marker.scale.y=.5
                marker.scale.z=.08
                marker.color.r,marker.color.g,marker.color.b,marker.color.a=.1,.35,.94,1.
                body.publish(marker)
            if started is None:
                if auto:
                    if count<90 or count%10 or not client.wait_for_server(ros.Duration(.05)):
                        rate.sleep()
                        continue
                    goal=MoveBaseGoal()
                    goal.target_pose.header.frame_id='map'
                    goal.target_pose.header.stamp=ros.Time.now()
                    goal.target_pose.pose.position.x=11.
                    goal.target_pose.pose.position.y=4.
                    goal.target_pose.pose.orientation.w=1.
                    client.send_goal(goal)
                started=now
            if not done:
                status='RUNNING' if auto else 'MANUAL'
                if auto:
                    state=client.get_state()
                    if state in (2,3,4,5,8,9):
                        status='SUCCEEDED' if state==3 else 'FAILED_%d'%state
                    elif now-started>90:
                        client.cancel_goal()
                        status='TIMEOUT'
                if gap<=0:
                    status='COLLISION'
                writer.writerow([round(z,5) for z in (now-started,x,y,h,v,w,length,gap,closest)]+[status])
                done=status not in ('RUNNING','MANUAL')
                if done:
                    ros.loginfo('%s: %.2f s, %.3f m, min gap %.3f m',status,now-started,length,closest)
            rate.sleep()

if __name__=='__main__':
    main()
