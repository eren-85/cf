using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Duvar spawn sistemi - belirli aralıklarla duvar oluşturur
/// </summary>
public class WallSpawner : MonoBehaviour
{
    [Header("Spawn Ayarları")]
    public GameObject wallPrefab;
    public float spawnX = 10f; // Ekran dışı sağ

    [Header("Runtime")]
    private float spawnTimer = 0f;
    private List<GameObject> activeWalls = new List<GameObject>();
    private GameManager gameManager;

    private void Start()
    {
        gameManager = GameManager.Instance;
    }

    private void Update()
    {
        if (!gameManager.isAlive) return;

        spawnTimer += Time.deltaTime;

        if (spawnTimer >= gameManager.spawnInterval)
        {
            spawnTimer = 0f;
            SpawnWall();
        }
    }

    private void SpawnWall()
    {
        GameObject wallObj = Instantiate(wallPrefab, new Vector3(spawnX, 0, 0), Quaternion.identity);
        Wall wall = wallObj.GetComponent<Wall>();

        if (wall != null)
        {
            wall.speed = gameManager.currentSpeed;
        }

        activeWalls.Add(wallObj);
    }

    public void ClearWalls()
    {
        foreach (GameObject wall in activeWalls)
        {
            if (wall != null)
            {
                Destroy(wall);
            }
        }
        activeWalls.Clear();
        spawnTimer = 0f;
    }
}
